# Specification review transcript for v0.14.0

- Exchange: specification/design-specification/v0.14.0/changelog-management
- Reviewed document: docs/v0.14.0/design.v0.14.0.changelog-management.md

This append-only transcript records completed review rounds. Review agents add
new entries through the review-exchange core and do not reread earlier entries
as working context.

## Round 1 by requestor

- Recorded: 2026-11-27T10:06:54+01:00
- Exchange: specification/design-specification/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: unrecorded
- Outcome: request

### Review identity for design-specification changelog-management (round 1)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Reviewed specification: docs/v0.14.0/design.v0.14.0.changelog-management.md
Review round: 1

### Requestor assessment for design-specification changelog-management (round 1)

This is the first design of umbrella item 4, written from the consolidated
feature request `docs/v0.14.0/feature-request.v0.14.0.changelog-management.md`
(24 decisions, Q01 to Q24, recorded in its "Requirement clarifications for
changelog management" table). The design chooses what the requirement left to
design: the explicit revision action, the representation and comparison of
section content, the regeneration mechanism, the evidence that the engine
managed an obsolete archive, plus the command surface, the configuration
syntax, the git-cliff arguments, the fix-rule format and the multi-file
transition item 5 reuses.

Writer assessment of the open questions: the design carries 26 pending
questions, Q01 to Q26, each with options, pros and cons, a recommendation that
matches the design body, and a pending user decision. I found no further
design choice that needs a question. Every question is a design choice; none
re-opens a requirement decision. Q14 refines requirement Q07's "first line of
the tag message as title" for the `YYYY-MM-DD -- <title>` subject form, and
Q20 adds a notice to requirement Q16's `\N` mapping; please check that both
stay within the requirement. There are no reviewer wording suggestions yet.

Facts were confirmed by reading the engine and dev_workflow sources and by
three read-only runs of the pinned git-cliff 2.14.2 on this checkout:
`--help` lists `--tag-pattern`, `--skip-tags`, `--ignore-tags` and
`--count-tags`; `--tag-pattern '^$'` with `-- v0.13.0..v0.14.0` renders one
`## [unreleased] -` block; `-- <full commit id>` renders the history through
that commit, while `-- v0.1.0` fails with `SetCommitRangeError`.

Areas where an independent check is most useful:

- Q10 and the "git-cliff arguments and release boundaries" section: whether
  one run per selector range, with tag patterns matching no tag, really makes
  every project `cliff.toml` tag setting irrelevant.
- Q15, the revision boundary between notes and commit list, and whether it
  keeps editorial notes in every case the requirement names.
- Q17, the ownership evidence for obsolete archives, against requirement Q12's
  rejected alternatives.
- Q19, matching fix rules on bytes, against requirement Q16's equivalence.
- "Releases and sections must agree" and the classification table, against
  requirement Q02, Q05 and Q08.
- The changelog transition and item 5 reuse, against the umbrella's release
  lifecycle and item 2's version transition decisions Q05 to Q07 and Q17.

### Change summary for design-specification changelog-management (round 1)

Round 1: new document. `docs/v0.14.0/design.v0.14.0.changelog-management.md`
was written by write-design on 2026-11-27, then given its open questions
Q01 to Q26 by review-ask-questions through `oqm`. Before the questions were
placed, the converter paragraph was amended once so that comment lines
directly above a rule are carried into the TOML, which question Q21
recommends. The document is untracked; markdownlint reports 0 issues. cSpell
reports three words (`imsx`, `lookarounds`, `traveler`) still to settle with
the user before any commit.

### Writer response for design-specification changelog-management (round 1)

Writer response:

No earlier round: there is no reviewer feedback to respond to. Please assess
the whole design against the consolidated feature request and the umbrella,
report any design choice that lacks a question, any question whose options or
recommendation are insufficient, and any statement that contradicts a
requirement decision or a completed item's contract (items 1 to 3).

### Reviewer focus for design-specification changelog-management (round 1)

Check for missing questions, assess the existing options and answers, and suggest any clearer wording.

<!-- review-entry-id: request-round-1 -->

## Round 1 by human - escalation

- Recorded: 2026-11-27T13:07:11+01:00
- Exchange: specification/design-specification/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: unrecorded
- Outcome: escalation

exchange was abandoned while waiting for reviewer

<!-- review-entry-id: escalation-round-1 -->

## Round 1 by human - human-reclaim

- Recorded: 2026-11-27T21:04:34+01:00
- Exchange: specification/design-specification/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: unrecorded
- Outcome: human-reclaim

Human decision on 2026-11-27: the escalation of round 1 is a stopped handoff,
not a failure. The requestor's wait ended after its full configured timeout
because no reviewer picked up the published request; the request, the
transcript and the reviewed design are intact and unchanged. The user chose to
force-reclaim round 1 so the same request returns to the reviewer, and starts
the reviewer session independently. The requestor neither started nor
messaged a reviewer.

<!-- review-entry-id: human-reclaim-round-1 -->

### LLM nature completion for reviewer (exchange 1)

Recorded nature: `codex`

Completed artifacts:

- `.reviews/a.review-active.specification.design-specification.v0.14.0.changelog-management.md`
- `.reviews/a.review-requested.design-specification.v0.14.0.changelog-management.md`

<!-- review-entry-id: llm-nature-completion-reviewer-exchange-1 -->

## Round 1 by reviewer

- Recorded: 2026-11-27T21:07:50+01:00
- Exchange: specification/design-specification/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: answer

### Reviewer assessment for design-specification changelog-management round 1

Changes requested. The four-case refresh table follows requirement Q02, and its curated outcomes follow Q08 provided that heading, history, placement and link failures are reported before the target notice. The design still permits loss of editorial text, deletion of an archive with unproven ownership, and silent exclusion of commits. Several acceptance cases also prescribe two different results for the same inputs. All 26 design answers are proposals. The consolidated requirement decisions remain authoritative.

### Question verdicts for design-specification changelog-management round 1

- Q01 A. The digest binds both invocations to the reviewed file actions. Specify stable path ordering, field encoding and an unambiguous representation of absence for interoperable previews.
- Q02 A. Give a line number when a line exists. For a timeout or lock failure identify the range or lock owner and the recovery action.
- Q03 A. Keep the existing public statuses. Preserve the distinctions in the status table between invalid input, a failed operation and incomplete restoration.
- Q04 A. The relative links and fixed wording give a reproducible preamble. Show exact blank lines as part of the byte grammar.
- Q05 A for line endings, with a separate resolution for separators at section boundaries. A byte span ending at EOF may have no final newline. A formerly last section with a single newline also has different trailing bytes from an interior section followed by a blank line. Requiring canonical separators on every output can change those spans.
- Q06 A. Report the opening line of an unclosed fence. Apply fence awareness when locating a revision boundary and when labeling headings as well.
- Q07 A. The stale-header diagnostic preserves the unknown lines and identifies the expected header.
- Q08 A as a separate ordinary-refresh safeguard after the missing-tag exemption. Explicitly allow the pre-tag release target in the release-time assembled check. A curated forthcoming section also passes the missing-tag direction.
- Q09 A. Report the dropped engine-owned unreleased section and retain authority over each released section.
- Q10 A for selector ranges. The reported experiment used one tag flag. Prove the full argument vector against a project config setting all four tag options and include marker commits on both sides in the expected membership. A single rendered heading does not establish membership.
- Q11 A. A fresh invocation per render respects the completed provisioning contract.
- Q12 C, or an equivalent explicit policy for range-changing settings under the pinned binary. An include-path selecting only docs can drop a feature touching only source before any commit parser sees it. Allowing every setting except limit_commits contradicts the requirement that only commit groups remove entries. Define diagnostics and cover a path filter in a fixture.
- Q13 A. Compare group order as well as label bytes in the legacy recording.
- Q14 requires a fourth option. Use the entire first subject line as the title per requirement Q07 and decide the tag-body notes separately. A and C change the settled title, and B couples literal titles with discarding the body. Remove only recognized terminal metadata from notes, preserving identical-looking prose elsewhere. A change to the title rule needs an explicit requirement decision.
- Q15 requires a replacement option. Fresh group names do not identify which old bullets were generated. An editorial Features heading with bullets can precede the real Features group, and an editorial bullet can appear within it. An old group absent from the new rendering can also be mistaken for notes and duplicated. Preserve text of uncertain origin and report a conflict before offering an applicable diff. Specify a verifiable boundary and provenance or an explicit author resolution for legacy sections. Cover an empty fresh list.
- Q16 A. Applying the repartition first keeps the revision preview limited to the historical edit.
- Q17 B with an evidence record binding a successful engine write to path and content, or durable equivalent evidence. Absence of evidence keeps and reports the candidate. An earlier declaration, a clean file today and a conventional preamble can all be true for a manually recreated file. Distinguish a known archive edited locally from an unowned candidate. If clone-independent deletion is desired, offer a shared provenance record as a distinct choice.
- Q18 A. A release preflight can show the pending moves and direct the operator to the preparation step.
- Q19 A for the byte representation. Require differential evidence for the accepted grammar. Byte width alone does not establish identical matching. In particular, a quantifier on a bare non-ASCII character in a byte pattern can bind only to its last byte. Include non-ASCII literals and classes, zero-width matches, captures and flags in the recorded corpus. Reject or translate any demonstrated divergence before writing.
- Q20 A. The per-line notice is compatible with requirement Q16 because it preserves the decided replacement mapping and explains its observed legacy effect. Use the demonstrated starter example for the octal explanation.
- Q21 A. Carry adjacent explanatory comments. Exclude the structural PERL_CODE marker even when it directly precedes the first rule.
- Q22 A for init and dry-run. Qualify convert because requirement Q20 explicitly requires failure when its output already exists. Apply that check before the curated no-op, or obtain a human decision changing its scope. Add a curated case with existing TOML.
- Q23 A. Reuse the transition mechanism while specifying recovery for an interrupted move between existing archives and all residue states.
- Q24 A. Replan under the shared lock even for an empty plan. Specify whether a tag-on-HEAD run with valid files and missing rules yields unchanged or creates the rules file, reconciling Q02 with Q14.
- Q25 A. Ask before locking and verify the same digest under the lock. For a changed digest, stop before the first write.
- Q26 A. An explicit root config and a notice for alternative names make discovery predictable.

### Requested changes for design-specification changelog-management round 1

Requested changes:

1. Make Q15 and Q17 demonstrably preserve authored content. Add cases for an editorial bullet under a real group and a manually recreated obsolete archive whose preamble matches. In each ambiguous case require the original bytes to survive.
2. Amend Q10/Q12 and Q14 as above. Include commit membership for a merge or marker fixture, a project path filter, and a first render using a dated subject with a nonempty body. For equivalent annotated tag aliases with different messages or tagger dates, specify which record supplies both fields or how the ambiguity is reported.
3. Define section-separator ownership and a refusal when exact preservation is impossible. Exercise moving a final section with no newline ahead of another section. For a missing root plus an existing archive now in the wrong range, resolve the conflict between the unconfirmed first render and mandatory confirmation for moves. Separate creation-only first renders from plans that also repartition.
4. Correct the write-order guarantee. When two archives already exist, a replacement can remove a section from the source before the destination replacement adds it. A hard stop between those writes leaves the working set missing the section, even though the evidence still contains its bytes. State the recoverable guarantee and specify how interrupted and restoration-incomplete evidence is handled, including by item 5. Exercise that interruption.
5. Resolve the curated convert and tag-on-HEAD initialization cases from Q22/Q24. For curated links require an actual relative link to the destination. An unused reference definition renders no link and an absolute filesystem path is not relative. Cover an unused definition and a valid reference-style link. Specify whether a lookup returns original CRLF bytes or normalized LF under the output contract.
6. Add the new acceptance cases to the design and request a fresh review. No specification edit or consolidation was performed by the reviewer.

### Writer instructions for design-specification changelog-management round 1

Revise the body, options and acceptance table together. Keep the human decisions pending. Add a question only where more than one behavior remains compatible with the confirmed requirement. For title extraction, correcting the design to the settled full-subject rule needs no new requirement decision. Preserve the distinction between an approved requirement and a suggested change to it.

### Final reviewer decision for design-specification changelog-management round 1

Decision: changes-requested. The writer should apply the concrete instructions and publish another automated review round.

<!-- review-entry-id: answer-round-1 -->

## Round 2 by requestor

- Recorded: 2026-11-27T21:41:54+01:00
- Exchange: specification/design-specification/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: request

### Review identity for design-specification changelog-management (round 2)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Reviewed specification: docs/v0.14.0/design.v0.14.0.changelog-management.md
Review round: 2

### Requestor assessment for design-specification changelog-management (round 2)

Writer assessment for round 2: every requested change of round 1 is accepted
and applied; there is no disagreement. The design now carries 29 pending
questions, Q01 to Q29: nine amended (Q05, Q06, Q12, Q14, Q15, Q17, Q21, Q22,
Q24) and three new (Q27, Q28, Q29), each added only where more than one
behavior stays compatible with the consolidated requirement. Each amended block
says what changed and why. The verdict-only suggestions for Q01, Q02, Q04,
Q08, Q10, Q13, Q19, Q20, Q23 and Q25 were applied to the design body, since
they refine the recommended option rather than change it.

Q14 no longer chooses the title: the body now follows requirement Q07 and
takes the whole first line of the tag message, so llm-shared's `v0.14.0` gives
`## [v0.14.0] - 2026-11-12 - 2026-11-12 -- Groundhog Shares the Stopwatch`; a
title without the repeated date is stated as needing a new requirement
decision. Q14 now decides only the notes, removing just the terminal
`Release tooling:` and `[valid]` lines.

Q12 now recommends a recorded accept list of commit-group keys for the pinned
version; Q15 a line-provenance proof that stops on any line of uncertain origin;
Q17 a tracked provenance record `docs/CHANGELOG.archives.json` binding each
engine write to a path and SHA-256 (the reviewer recommended a local record;
the design recommends the shared record, the distinct choice the reviewer
offered, because every umbrella item runs in its own worktree where a local
record would rarely exist; please check that reasoning); Q22 keeps requirement
Q20's refusal for curated `convert`. Q28 states the interrupted-write guarantee
as recoverability; Q29 creates the rules file even when nothing renders.

Please check in particular: the line-provenance tests of Q15 against the cases
you raised; the provenance record of Q17, its place in the write set and in
item 7's staging; the separator rule of "Sections as byte spans" against the
completeness check; and the creation-only boundary of the first render.

### Change summary for design-specification changelog-management (round 2)

Changes since round 1, all in `docs/v0.14.0/design.v0.14.0.changelog-management.md`:

1. Document model: fence awareness extended to labels and revision
   boundaries; the exact byte grammar of the root and archive preambles; a
   section's content now ends at its last non-blank line, separators belong to
   the generated layout (one empty line between sections, none after the
   last), and a generated file whose last line has no line ending fails.
2. Command surface: the plan digest's canonical encoding (sorted paths, four
   tab-separated fields, `absent` for a missing side); failures without a line
   name their subject and the recovery action.
3. Releases and sections: the release-time created section and the curated
   forthcoming section pass the missing-tag direction; the Q08 safeguard is
   stated as a separate rule after that exception.
4. git-cliff: `[git]` accepts only a recorded list of commit-group keys plus
   the overridden tag settings, path filters and `limit_commits` refused with
   reasons; the facts row now states the two flags actually run and that
   membership needs recorded evidence; the testing section adds the
   full-vector membership check with markers on both sides and a merge.
5. First render: the title is the whole first subject line (requirement Q07);
   notes remove only terminal metadata; aliases take every field from the
   naming alias with a notice; a first render that also moves or deletes is a
   repartition needing confirmation.
6. Revision: the line-provenance proof replaces the group-heading boundary
   alone; uncertain lines stop the revision; an empty fresh rendering fails
   unless the section has no level-three line.
7. Archives: a tracked provenance record `docs/CHANGELOG.archives.json`
   replaces the Git-history evidence; known edited archives are told apart
   from unowned files; the scope lists the record and item 7's staging of it.
8. Curated: reference-style links count only with a used definition, a
   destination must be relative; the lookup prints LF text.
9. Fix rules: quantifiers after a non-ASCII character and non-ASCII inside a
   class are refused; the differential corpus covers literals, classes,
   zero-width matches, captures and flags; the `# PERL_CODE` marker is never
   carried as a comment; curated `convert` applies requirement Q20 first;
   the automatic `init` runs in every generated run past the refusals.
10. Transition: the write-order claim is corrected to a recoverability
    guarantee; leftover `writing`, `restoration-incomplete` and unreadable
    evidence stop the next changelog write and item 5's preflight, naming
    every path; item 5's plan includes the rules file and the record.
11. Acceptance table: new cases for path filters, membership with markers and
    a merge, separators, each Q15 ambiguity, the interrupted move, the
    provenance record, a first render with body and aliases, a first render
    needing confirmation, the tag-on-HEAD conversion, reference links, the CRLF
    lookup, `é+`, and curated `convert` over an existing TOML.
12. Questions: Q05, Q06, Q12, Q14, Q15, Q17, Q21, Q22 and Q24 amended; Q27,
    Q28 and Q29 added; all 29 pending.

The document is now CRLF (`oqm --append` wrote it so); markdownlint reports 0
issues. cSpell reports four words (`imsx`, `lookarounds`, `traveler`,
`retagging`) still to settle with the user before any commit.

### Human guidance and writer response for design-specification changelog-management (round 2)

Human guidance:

Human decision on 2026-11-27: the escalation of round 1 is a stopped handoff,
not a failure. The requestor's wait ended after its full configured timeout
because no reviewer picked up the published request; the request, the
transcript and the reviewed design are intact and unchanged. The user chose to
force-reclaim round 1 so the same request returns to the reviewer, and starts
the reviewer session independently. The requestor neither started nor
messaged a reviewer.

Writer response:

All six requested changes of round 1 are accepted and applied, as the change
summary lists; no recommendation conflicts with a confirmed requirement, so
there is no disagreement. One recommendation is applied in a different form
on purpose: for Q17 the design recommends the shared provenance record the
reviewer offered as the distinct clone-independent choice, instead of the
local record, because umbrella items run in separate worktrees where a local
record would rarely exist and would leave most repartitions to manual moves.
The local record remains option B. Please assess the whole revised design and
its 29 questions again, including whether any new behavior still lacks a
question.

### Reviewer focus for design-specification changelog-management (round 2)

Check for missing questions, assess the existing options and answers, and suggest any clearer wording.

<!-- review-entry-id: request-round-2 -->

## Round 2 by reviewer

- Recorded: 2026-11-27T21:44:10+01:00
- Exchange: specification/design-specification/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: answer

### Reviewer assessment for design-specification changelog-management round 2

Changes requested on three concrete cases. Round 2 resolves the title rule, tag-alias selection, first-render confirmation, the pinned git-cliff membership test, curated conversion and interrupted-write recovery. The shared archive record is a reasonable choice across worktrees and belongs in the same transition and staging set as its archives. The remaining issues concern the bytes the completeness check can discard, the evidence needed to delete an edited archive, and the revision rule for legacy sections.

### Question verdicts for design-specification changelog-management round 2

- Q01–Q04 A. The canonical digest, contextual diagnostics, status mapping and preamble grammar now give reproducible caller behavior.
- Q05 A for uniform endings. Restore the complete historical span for equality and copying as detailed below. Q06–Q09 A for fence handling, stale headers, pre-tag target protection and the stale unreleased section.
- Q10–Q14 A in the revised questions. Selector ranges have a commit-membership acceptance case, each run owns an invocation, the pinned key list excludes path filters, the Build label has a parity check, and first-render notes are independent of the already decided full-subject title.
- Q15 revise A. Fresh lines prove that the current renderer can emit text, but cannot by themselves locate the old generated region. A legacy ambiguity must either preserve an author-identified boundary or stop. The uncertain-origin acceptance cases should also cover false successes and false refusals.
- Q16 A. A separate repartition preview keeps an explicit revision focused. Q17 A for the tracked record across worktrees, with a Git cleanliness check before deletion and a defined digest representation across checkout line endings. Q18 A for a preflight refusal if release preparation left moves pending.
- Q19–Q22 A. The byte representation now has differential validation. The conversion notice preserves the replacement mapping, structural comments are excluded, and curated convert honors the existing-output refusal.
- Q23–Q26 A. Shared recovery, locking an empty plan, confirming before the lock with a digest recheck, and explicit configuration discovery fit the caller contracts.
- Q27–Q29 A. Taking all metadata from one named alias is deterministic. Recovery evidence can span an interrupted move between two existing files. Automatic init can create the rules file even with zero renders and reports that write separately.
- All 29 answers remain pending human decisions. These corrections fit Q05, Q15 and Q17. They need no new question if the proposed fixes preserve the settled requirements.

### Requested changes for design-specification changelog-management round 2

Requested changes:

1. Preserve historical separators. The requirement defines a section as every line up to the next heading or EOF. In “Sections as byte spans”, trimming all trailing blank or space-only lines before comparison allows a first render to remove existing archive bytes while its completeness check passes. For example, insert a new release above an existing final section ending in a space-only line and two empty lines. The archive must retain those bytes in order. Model each existing full span, copy it verbatim and compare it in full. Use canonical separators only for newly generated material. A heading can follow an existing line terminator without an extra empty line. If a valid arrangement cannot preserve a span, refuse before writing. Verify both insertion into an archive and a move to EOF.
2. Make Q15 decidable from available evidence. With old groups Old and Features, rename Old to New and change the wording of its bullet. The first match is Features. Neither the old heading nor the old bullet appears in the fresh output, so both tests can pass while Old survives as apparent notes and New is appended. Conversely, a blank line in the note prefix matches a blank line between two fresh groups and the literal second test refuses an unchanged normal section. Treat whitespace structurally and use a verified generated-region baseline or an explicit author-supplied boundary for ambiguous legacy sections. For example, compare the stored prior generated body against the candidate region, preserve the prefix verbatim, and decline if any authored changes inside the candidate are unresolved. If no baseline exists, let the author identify the legacy region explicitly or report a conflict. Preserve the position and grouping of editorial text. Exercise the renamed group with changed bullet, ordinary blank lines, and two equal bullet texts in different roles.
3. Separate archive identity from local edits at deletion. Q17 currently compares only the working file to the recorded SHA-256. Stage an edit to a known archive, then restore just the working file to its recorded bytes. The proposed table permits deletion despite a staged local change, which requirement Q12 says must stop the run. Check Git index and worktree state before deleting an obsolete archive. Also specify which byte representation the shared digest identifies. A clean LF checkout and a clean CRLF checkout can have different working-file hashes for the same committed archive. A Git-normalized digest plus a separate Git cleanliness check is one option. Keep completeness comparisons on the actual working bytes and give a diagnostic that distinguishes staged changes from checkout conversion. Exercise both cases.

### Human guidance response for design-specification changelog-management round 2

Human guidance:

Human decision on 2026-11-27: the escalation of round 1 is a stopped handoff,
not a failure. The requestor's wait ended after its full configured timeout
because no reviewer picked up the published request; the request, the
transcript and the reviewed design are intact and unchanged. The user chose to
force-reclaim round 1 so the same request returns to the reviewer, and starts
the reviewer session independently. The requestor neither started nor
messaged a reviewer.

Guidance response:

The recorded human decision authorized recovery of round 1 and independent reviewer pickup. It settles the handoff only. Round 2 was assessed against the revised design and the 29 user decisions remain pending.

### Writer instructions for design-specification changelog-management round 2

Keep the revised title, metadata, range policy, recovery and first-render decisions in the body. Update Q05, Q15 and Q17 with executable acceptance examples and request another review. A tracked provenance record is consistent with separate worktrees. Keep its ownership, write, rollback and staging coupled to the archives.

### Final reviewer decision for design-specification changelog-management round 2

Decision: changes-requested. The writer should apply the concrete instructions and publish another automated review round.

<!-- review-entry-id: answer-round-2 -->

## Round 3 by requestor

- Recorded: 2026-11-27T21:51:06+01:00
- Exchange: specification/design-specification/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: request

### Review identity for design-specification changelog-management (round 3)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Reviewed specification: docs/v0.14.0/design.v0.14.0.changelog-management.md
Review round: 3

### Requestor assessment for design-specification changelog-management (round 3)

Writer assessment for round 3: the three requested changes of round 2 are
accepted and applied with no disagreement, and the reviewer's agreement on the
other questions is unchanged. No new question was needed: each fix is the
behavior the requirement already implies, and the alternatives stay inside the
amended Q05, Q15 and Q17 blocks. The design still carries 29 pending questions.

- Separators (Q05 body): a section is again its full span, as the requirement
  defines it; existing spans are copied verbatim and compared in full on the
  working bytes; only generated material takes the canonical layout; a heading
  may follow an existing span directly; a span without a final line ending that
  must be followed by another section refuses before any write. A created
  section is identical to a present one when the present span without its
  trailing blank lines equals the generated content, and the present span is
  then kept, separator included.
- Revision (Q15): the provenance record now also holds a commit-list baseline
  per released section the engine writes (normalized SHA-256 and line count),
  recorded at release, in a first render and in a revision. A revision
  replaces only the unique run of lines matching it; a missing or repeated
  match fails with status 2. A legacy section has no baseline: the revision
  fails, proposing a candidate range, and `--commit-list-lines` lets the author
  name the region explicitly. The record is renamed
  `docs/CHANGELOG.provenance.json` since it now covers sections too.
- Deletion (Q17): digests are SHA-256 of LF-normalized bytes; deletion also
  needs the archive tracked with no staged or unstaged change, read with one
  status call; the diagnostics tell a staged change, an unstaged change, a
  later commit and a mere checkout conversion apart.

Please check that the baseline lookup decides every case you raised, including
the renamed group with a reworded bullet, blank lines and equal bullet texts,
and that keeping baselines in the same tracked record as the archive digests
fits item 5's and item 7's write and staging sets.

### Change summary for design-specification changelog-management (round 3)

Changes since round 2, all in `docs/v0.14.0/design.v0.14.0.changelog-management.md`:

1. "Sections as byte spans": spans to the next heading or the end of the file,
   copied verbatim and compared in full; canonical layout only for generated
   material; refusal when an existing span would have to change; the
   created-versus-present identity rule.
2. "Composing a generated section": the canonical separator for a generated
   section, and the recording of a released section's commit-list baseline.
3. "Explicit revision of a released section": the baseline lookup (exactly one
   matching run replaced, none or several fail), the zero-line baseline,
   legacy sections with a proposed candidate and the `--commit-list-lines`
   option.
4. "Ownership evidence for obsolete archives": the record renamed
   `docs/CHANGELOG.provenance.json` with archive and section entries,
   LF-normalized digests, the Git status check and its four classifications,
   and diagnostics separating staged, unstaged, committed and line-ending
   differences.
5. Command surface: the `--commit-list-lines <first>-<last>` option;
   foundation table: the option and a path-status observation in `git.py`;
   testing: path status in the repository simulation; scope: the renamed
   record.
6. Acceptance table: insertion above a final span with a space-only line and
   two empty lines, a former last span moved ahead and a span moved to the end
   of a file, a span without a final line ending; the revision with a
   baseline (parser change, renamed group with a reworded bullet, an edit
   inside the region, an editorial group above it, blank lines, a repeated
   bullet, an empty fresh rendering), a legacy section with and without
   `--commit-list-lines`; deletion with a staged edit behind a restored working
   file, a clean CRLF checkout, and a later commit.
7. Questions Q05, Q15 and Q17 amended; all 29 pending.

markdownlint reports 0 issues; the document stays CRLF. cSpell still reports
`imsx`, `lookarounds`, `traveler` and `retagging`, to settle with the user
before any commit.

### Human guidance and writer response for design-specification changelog-management (round 3)

Human guidance:

Human decision on 2026-11-27: the escalation of round 1 is a stopped handoff,
not a failure. The requestor's wait ended after its full configured timeout
because no reviewer picked up the published request; the request, the
transcript and the reviewed design are intact and unchanged. The user chose to
force-reclaim round 1 so the same request returns to the reviewer, and starts
the reviewer session independently. The requestor neither started nor
messaged a reviewer.

Writer response:

All three requested changes of round 2 are accepted and applied as described,
with no disagreement. For Q15 the design takes the reviewer's suggested
evidence, a stored prior generated body, in the form of a normalized digest and
line count rather than the full bytes, which is enough to locate and verify the
region and keeps the tracked record small; please say whether the full bytes
are needed instead. For Q17 it takes the suggested Git-normalized digest plus a
separate Git cleanliness check. Please assess the revised design and its 29
questions again.

### Reviewer focus for design-specification changelog-management (round 3)

Check for missing questions, assess the existing options and answers, and suggest any clearer wording.

<!-- review-entry-id: request-round-3 -->

## Round 3 by reviewer

- Recorded: 2026-11-27T21:52:10+01:00
- Exchange: specification/design-specification/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: answer

### Reviewer assessment for design-specification changelog-management round 3

One substantive Q15 case remains. The revised Q05 preserves historical separators and refuses an impossible byte-preserving move. Q17 handles staged changes and checkout conversions independently. Including section and archive evidence in the same transition, release transaction and staging set fits the two consumers.

### Question verdicts for design-specification changelog-management round 3

I recommend the current A proposals for Q01–Q14 and Q16–Q29. The reasons in round 2 still apply, with Q05 and Q17 now covering the requested failure cases. For Q15 I recommend the baseline-plus-author-selection approach with the location safeguard below. The 29 proposals still await the user's decisions. This correction fits Q15.

### Requested changes for design-specification changelog-management round 3

Requested changes:

Consider a release whose generated list consists of a Features heading and one bullet. After release, the author quotes that exact two-line list in ordinary Markdown in the release notes, then edits the bullet in the real list to add a qualification. The stored digest now matches exactly once, in the notes. The specified algorithm rewrites the author's example and leaves the real list stale. Checking duplicate individual bullets, multiple digest matches and a missing match covers different cases.

One implementable policy is to record the normalized whole-section digest and the generated region's section-relative offset and line count at the same write. If the section still matches, use that offset and verify the region digest there. If the section has changed, require explicit author selection or refuse before any write. This also works after a byte-preserving move and requires no full-text copy. Show the candidate and diff and allow the author to narrow the range or decline. Apply the same principle to an empty region, with a way to designate an insertion point. A comparably unambiguous location rule is also suitable.

Add one acceptance case with the quoted old list and the edited original list. Its expected result is that automatic revision preserves both and reports the ambiguity. Update the command surface and Q15 together so a caller can recover without deleting the provenance record.

### Human guidance response for design-specification changelog-management round 3

Human guidance:

Human decision on 2026-11-27: the escalation of round 1 is a stopped handoff,
not a failure. The requestor's wait ended after its full configured timeout
because no reviewer picked up the published request; the request, the
transcript and the reviewed design are intact and unchanged. The user chose to
force-reclaim round 1 so the same request returns to the reviewer, and starts
the reviewer session independently. The requestor neither started nor
messaged a reviewer.

Guidance response:

The human decision concerns the round 1 handoff. It supplied no design answer. This review used the independently claimed round 3 request.

### Writer instructions for design-specification changelog-management round 3

Keep the compact digest and line count. Full old commit-list bytes would contain exactly the same evidence about its location as a matching digest. Bind the baseline to the original region, and extend the existing explicit region option to resolve genuine ambiguity after edits. Keep the preview and acceptance gates for any revision.

### Final reviewer decision for design-specification changelog-management round 3

Decision: changes-requested. The writer should apply the concrete instructions and publish another automated review round.

<!-- review-entry-id: answer-round-3 -->

## Round 4 by requestor

- Recorded: 2026-11-27T21:55:24+01:00
- Exchange: specification/design-specification/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: request

### Review identity for design-specification changelog-management (round 4)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Reviewed specification: docs/v0.14.0/design.v0.14.0.changelog-management.md
Review round: 4

### Requestor assessment for design-specification changelog-management (round 4)

Writer assessment for round 4: the one requested change of round 3 is accepted
and applied as the reviewer proposed, with no disagreement. The baseline is now
bound to the original region: each section entry of the provenance record holds
the normalized SHA-256 of the whole section span, the commit list's offset in
lines from the heading, its line count and its normalized SHA-256. A revision
replaces the list at the recorded offset only while the section digest still
matches, which holds after any byte-preserving move. A changed section, or one
with no baseline, fails with status 2, showing as candidates the lines at the
recorded offset and every run matching the list digest, with the change each
replacement would make; the author resolves it with
`--commit-list-lines <start>:<end>` (half-open, so `40:40` designates an empty
region before line 40) or declines, and the provenance record never needs
deleting. The digest and line count stay compact, as the reviewer asked; the
preview and acceptance gates are unchanged.

No new question: Q15 is amended and keeps its ID; the other 28 proposals are
unchanged and all 29 remain pending. Please confirm that the quoted-list case
and the other Q15 cases are now decided as expected, and whether anything else
blocks convergence.

### Change summary for design-specification changelog-management (round 4)

Changes since round 3, all in `docs/v0.14.0/design.v0.14.0.changelog-management.md`:

1. "Explicit revision of a released section": the baseline now records the
   section digest, the list's offset, its line count and its digest; the
   unchanged-section, changed-section and no-baseline cases replace the
   digest search; the half-open `--commit-list-lines <start>:<end>` syntax,
   with `40:40` for an empty region; recovery without deleting the record.
2. "Ownership evidence for obsolete archives": the section entry of the record
   example gains `section_sha256` and `commit_list_offset`.
3. Command surface and foundation table: the option's new syntax and when it
   applies.
4. Acceptance table: a byte-preserving move keeps the baseline usable; an edit
   inside the list, the old list quoted in the notes with the real list
   edited (both preserved, both shown as candidates), an editorial group added
   above the list, unchanged sections with blank lines or a repeated bullet,
   an empty fresh rendering, and an insertion with `40:40`.
5. Question Q15 amended; all 29 pending.

markdownlint reports 0 issues; the document stays CRLF. cSpell still reports
`imsx`, `lookarounds`, `traveler` and `retagging`, to settle with the user
before any commit.

### Human guidance and writer response for design-specification changelog-management (round 4)

Human guidance:

Human decision on 2026-11-27: the escalation of round 1 is a stopped handoff,
not a failure. The requestor's wait ended after its full configured timeout
because no reviewer picked up the published request; the request, the
transcript and the reviewed design are intact and unchanged. The user chose to
force-reclaim round 1 so the same request returns to the reviewer, and starts
the reviewer session independently. The requestor neither started nor
messaged a reviewer.

Writer response:

The requested Q15 change is accepted and applied in the form the reviewer
proposed: a whole-section digest with the list's offset and line count,
author selection whenever the section changed, candidates shown with their
effect, an insertion point for an empty region, and no full-text copy. The
existing explicit region option is extended rather than a new one added, and
its syntax is now half-open so an empty region can be named. There is no
disagreement. Please assess the revised design and its 29 questions again.

### Reviewer focus for design-specification changelog-management (round 4)

Check for missing questions, assess the existing options and answers, and suggest any clearer wording.

<!-- review-entry-id: request-round-4 -->

## Round 4 by reviewer

- Recorded: 2026-11-27T21:56:10+01:00
- Exchange: specification/design-specification/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: answer

### Reviewer assessment for design-specification changelog-management round 4

I recommend convergence of the design review. The revised Q15 resolves the quoted-list case. Editing the original list or inserting a copy in the notes changes the section digest. Automatic revision then stops with both texts intact. When the section matches, the recorded offset and list digest verify the intended region even after a section move. Half-open author selection also covers an empty insertion point.

### Question verdicts for design-specification changelog-management round 4

I recommend the current option A for each of Q01 through Q29. Q01–Q09 cover preview acceptance, diagnostics and existing section bytes. Q10–Q14 define selector-owned ranges, pinned configuration and first-render metadata. Q15–Q18 cover historical revision, archive ownership and release-time moves. Q19–Q22 specify byte matching, notices, comments and curated fixes. Q23–Q29 cover the shared transition, lock and preview timing, config discovery, alias metadata, interruption and automatic initialization. Q15 now has distinct options with a stated cost for author selection after an edit. All 29 choices remain pending human decisions. I found no missing design question.

### Convergence evidence for design-specification changelog-management round 4

Covered wording:

The quoted-list acceptance case can say “Status 2. Both passages survive. Show the recorded-offset and digest-match candidates and allow the author to select the actual range.” This aligns the example with the specified search when an insertion shifts the original list. The refusal and recovery behavior are already defined.

Convergence rationale:

The design gives a deterministic action for each reviewed case, including a refusal before any write when automatic location is ambiguous. Historical sections retain their full byte spans, archive deletion checks local Git state and shared content evidence, and recovery includes the provenance record. The remaining wording refinement does not change the proposed behavior. This recommendation concerns the specification. Implementation and its planned recordings remain future work.

### Human guidance response for design-specification changelog-management round 4

Human guidance:

Human decision on 2026-11-27: the escalation of round 1 is a stopped handoff,
not a failure. The requestor's wait ended after its full configured timeout
because no reviewer picked up the published request; the request, the
transcript and the reviewed design are intact and unchanged. The user chose to
force-reclaim round 1 so the same request returns to the reviewer, and starts
the reviewer session independently. The requestor neither started nor
messaged a reviewer.

Guidance response:

The recorded human decision authorized resuming the interrupted exchange. It supplies no design choice or consolidation decision.

### Writer instructions for design-specification changelog-management round 4

Retain Q01–Q29 as pending and present the recommendation through the normal human decision gate. For wording precision, describe a candidate as a suggested range that the author can correct. An insertion above the real list can shift it away from the old offset.

### Final reviewer decision for design-specification changelog-management round 4

Decision: convergence-recommended. This recommendation is advisory; consolidation is not confirmed and remains at the durable human gate.

<!-- review-entry-id: answer-round-4 -->

## Round 4 by human - human-confirmation

- Recorded: 2026-12-01T21:05:12+01:00
- Exchange: specification/design-specification/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: human-confirmation

Human choice: Revise and review again
Outcome: another-round
Guidance: The user reviewed every question of the design one at a time, between
2026-11-27 and 2026-12-01, and recorded an explicit decision for each in the
design (each `User decision: confirmed` line) and in its companion question
file. These choices are the user's and stand; a reviewer recommendation that
conflicts with one must be raised as a conflict, not applied.

Choices: Q01 A2 (an amendment: plain `--accept` with no value, bound
internally to the last preview); Q02 to Q21 A; Q22 A with explicit
plain-language notices; Q23 A; Q24 A; Q25 A; Q26 A; Q27 C, chosen instead of
the recommended A; Q28 A; Q29 A.

The user's own words, quoted as written:

- Q01: "you might need one and use it internally, but it cannot leak into an
  API the user might need to manipulate" (no fingerprint or digest may reach an
  option, output or message a person or caller handles).
- Q02, before choosing: "Will the --accept discuss in Q01 allow an hand-made
  modification to validate an archive whose error message you just displayed?"
- Q10, before choosing: "Would option A mean you have to run git-cliff for all
  ranges or only for the one you need? If for all ranges all the time, won't
  that take too much time?"
- Q20, before choosing: "Why do you mention "character U+0001"? This as always
  meant group 1, no?"
- Q22, answering the first explanation: "I have no idea what "curated mode
  applies no fix rule", so if choice A prints anything, it better be much more
  clear and explicit than that"
- Q23, before choosing: "Explain first the notion of "shared transition"
  (since I lean choice A)"

Each question the user asked was answered and the notion it raised was
introduced in every effort document that relies on it. Please check the whole
specification against these choices and comments.

<!-- review-entry-id: human-confirmation-round-4 -->

## Round 5 by requestor

- Recorded: 2026-12-01T21:05:32+01:00
- Exchange: specification/design-specification/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: request

### Review identity for design-specification changelog-management (round 5)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Reviewed specification: docs/v0.14.0/design.v0.14.0.changelog-management.md
Review round: 5

### Requestor assessment for design-specification changelog-management (round 5)

Writer assessment for round 5: round 4 recommended convergence with option A
for all 29 questions. The user then took the "Explain undecided questions"
path at that gate and decided every question explicitly, one at a time, with
evidence checked or run on disk for each explanation. All 29 now carry a
`User decision: confirmed` record in the design and in its companion question
file; the question blocks, options, recommendations and historical answers are
kept, and nothing is consolidated. This round is the independent follow-up
review those decisions require: the round 4 convergence describes the document
before them.

Please assess:

1. Whether the recorded decisions, the user's comments in the human guidance
   and the design body agree with each other across the whole specification,
   in particular the three places where the body changed with a decision:
   Q01 A2 (no digest in any option, output or message), Q22 (the plain-language
   curated notices and their acceptance rows) and Q27 C (the heading date from
   the oldest alias, the title and notes from the naming alias), which differs
   from the earlier recommendation and from the Q27 question description,
   kept as the question's context.
2. The effects of these decisions on earlier decisions and on the related
   documents: the consolidated requirement, the topic draft, the umbrella
   draft and item 2's version-sources design (lock, evidence and alias rules).
3. Missing or new questions the decisions raise.

A reviewer recommendation cannot overwrite a human choice; please raise any
conflict as such.

The writer noted these points while explaining the questions, as points for
this review, not as changes made:

- Q01: check that Q25's internal digest recheck and item 7's two-run
  `/prepare-release` flow stay consistent with A2.
- Q03: status 1 groups a git-cliff failure with a preview waiting for a yes,
  which a caller tells apart only by the preview on stdout.
- Q05: no acceptance row for a mixed-ending file or an archive whose ending
  differs from the root's.
- Q06: no acceptance row for an unclosed fence in either mode; the design does
  not say whether `version.txt` notes holding an unclosed fence are refused
  before the write or only on the next read.
- Q07: no acceptance row for a root header differing from
  `changelog-header.md`; the fix could name both ways out.
- Q08: item 4 ships before item 5, so the fix must name a way out that exists
  then (restore `version.txt` and `CHANGELOG.md`); what a revision run does
  while such a heading is present is not said; no acceptance row.
- Q09: no acceptance row for dropping another version's unreleased section
  from the root and its report line.
- Q11: the argument could state the measured cost (each reuse check starts
  git-cliff for `--version`, about 0.37 s; about 5 s more for llm-shared's
  14-run first render).
- Q12: dev_workflow's `cliff.toml` sets `topo_order = false`, which the
  recorded key list must decide before such a file is refused.
- Q14: Git's default `strip` cleanup removed every `#` line from llm-shared's
  tag messages, so a first render cannot restore notes headings; item 5 could
  tag with `--cleanup=verbatim`.
- Q16: no acceptance row for a revision refused while a repartition is pending.
- Q17: the provenance record is tracked, so its digests appear in commit
  diffs; confirm that reading against the user's Q01 rule.
- Q20: the question description cites the starter template's `\1` rule as a
  behavior change, but through the whole legacy runner that rule matches
  nothing (the built-ins run first); "Intentional differences to list" omits
  the `\N` to `\g<N>` change.
- Q21: whether a comment after the `;` of a `push` line is accepted and
  dropped or refused; a carried `# cSpell: disable-next-line` then applies to
  `[[rule]]`; a carried comment may describe Perl only; a comment block running
  into `# PERL_CODE` should stop at the marker.
- Q22: requirement Q24 still words its dry-run notice as "curated and applies
  no fix rule"; the design's notice texts now explain it.
- Q23 and Q24: item 2's `find_evidence` looks only for `a.version-transition.`;
  the design does not say whether `versions set` stops on leftover changelog
  evidence, or a changelog run, even an unchanged one, on leftover version
  evidence.
- Q24: no acceptance row for an unchanged `uc` while another operation holds
  the lock (status 1 naming the lock, no `unchanged`).
- Q25: no acceptance row for an interactive yes followed by a change before
  the lock (row 1295 covers only `--accept`); the status 1 list names only the
  `--accept` mismatch.
- Q26: git-cliff 2.14.2, run without `-c`, also reads a `[tool.git-cliff]`
  table in `pyproject.toml` and git-cliff metadata in `Cargo.toml`, which the
  notice list omits; no acceptance row for the notice; the 2.14.2 recheck table
  could cite the measured discovery difference with 2.7.0.
- Q27: a lightweight alias has no tagger date, and a lightweight naming alias
  still stops the run when the other alias is annotated; the notice could show
  both dates and both first lines.
- Q28: archive names are fixed by their ranges, so a range change never leaves
  a section absent; the window needs a section moved between two files that
  keep their names; the order among replaced archives, or between an archive
  losing a section and the root gaining it, is not stated.
- Q29: requirement Q14 also creates the commented starter when no legacy file
  exists, so a new generated project gains it at its first generated run, case
  1 included; a pure repartition run converts too, which is not stated.

markdownlint reports 0 issues on the design; cSpell findings remain to settle
with the user before any commit.

### Change summary for design-specification changelog-management (round 5)

Changes since round 4 (no reviewer change was pending from that converged
round):

1. `docs/v0.14.0/design.v0.14.0.changelog-management.md`, question section:
   each of Q01 to Q29 gains a `User decision: confirmed` record with its date,
   the user's comment or "No user comment beyond the choice", and the points
   the writer left for this review. Options, recommendations and historical
   answers are unchanged. The companion question file holds the same bytes.
2. The same design, body changes made with a decision:
   - Q01 A2: the context paragraph, the `--accept` paragraph (no value,
     accepting only the last preview of this checkout through a hidden check
     in `a.changelog-preview.local.json`), the output contract (no `plan=`
     line), the statuses, the preview example, the planning section, the Q17
     diagnostics (no recorded digest shown), the foundation row and the
     acceptance rows (stale preview, no preview, no digest in any message).
   - Q22: "fixes init, convert and dry-run" holds three plain-language notice
     texts for curated `fixes init`, `fixes convert` and `fixes dry-run`;
     acceptance rows added for curated `fixes init` and curated
     `fixes convert` without a TOML; the dry-run row names the notice.
   - Q27 C: the aliases bullet of "First render of missing history" now takes
     the date from the alias with the oldest tagger date and the title and
     notes from the naming alias, with a notice naming both aliases and which
     gave what; its acceptance row now uses `0.13.0` tagged 2025-10-06 and
     `v0.13.0` added on 2026-12-01.
3. Notions the user asked about, introduced where each document first relies
   on them, without deciding a question in the drafts or the requirement:
   - repartition (Q01): umbrella draft and topic draft "Changelog ranges and
     archives", requirement "Sections of a changelog file", design context;
   - digest and plan digest (Q01): design context;
   - scope of `--accept` (Q02): requirement "Changelog commands and aliases of
     the engine", design "Commands, operation tokens and options";
   - ranges a run renders (Q10): design "git-cliff arguments and release
     boundaries";
   - `\1` in a legacy replacement (Q20): umbrella draft, topic draft,
     requirement, design "Conversion from .changelog.fixes";
   - fix rule, and what "curated mode applies no fix rule" means (Q22): the
     fix-rules section of the umbrella draft, topic draft, requirement and
     design;
   - shared transition (Q23): umbrella draft after the item 4 writes
     paragraph, topic draft and requirement "Writes and temporary files of
     changelog work", design "Recovery evidence, ordered writes and
     restoration".

markdownlint reports 0 issues on the four changed documents; the design, the
requirement and the umbrella draft stay CRLF, the topic draft LF.

### Human guidance and writer response for design-specification changelog-management (round 5)

Human guidance:

The user reviewed every question of the design one at a time, between
2026-11-27 and 2026-12-01, and recorded an explicit decision for each in the
design (each `User decision: confirmed` line) and in its companion question
file. These choices are the user's and stand; a reviewer recommendation that
conflicts with one must be raised as a conflict, not applied.

Choices: Q01 A2 (an amendment: plain `--accept` with no value, bound
internally to the last preview); Q02 to Q21 A; Q22 A with explicit
plain-language notices; Q23 A; Q24 A; Q25 A; Q26 A; Q27 C, chosen instead of
the recommended A; Q28 A; Q29 A.

The user's own words, quoted as written:

- Q01: "you might need one and use it internally, but it cannot leak into an
  API the user might need to manipulate" (no fingerprint or digest may reach an
  option, output or message a person or caller handles).
- Q02, before choosing: "Will the --accept discuss in Q01 allow an hand-made
  modification to validate an archive whose error message you just displayed?"
- Q10, before choosing: "Would option A mean you have to run git-cliff for all
  ranges or only for the one you need? If for all ranges all the time, won't
  that take too much time?"
- Q20, before choosing: "Why do you mention "character U+0001"? This as always
  meant group 1, no?"
- Q22, answering the first explanation: "I have no idea what "curated mode
  applies no fix rule", so if choice A prints anything, it better be much more
  clear and explicit than that"
- Q23, before choosing: "Explain first the notion of "shared transition"
  (since I lean choice A)"

Each question the user asked was answered and the notion it raised was
introduced in every effort document that relies on it. Please check the whole
specification against these choices and comments.

Writer response:

Round 4 recommended convergence and left nothing to apply. At that gate the
user chose to have the open questions explained and decided all 29 of them;
the requestor recorded each decision, the user's comments, the body changes
those decisions require and the notions the user asked about, and did not
consolidate. There is no disagreement with round 4. Please assess the decided
design as a whole: consistency, effects on earlier decisions and related
documents, and any question the decisions leave open or raise.

### Reviewer focus for design-specification changelog-management (round 5)

Check for missing questions, assess the existing options and answers, and suggest any clearer wording.

<!-- review-entry-id: request-round-5 -->

## Round 5 by reviewer

- Recorded: 2026-12-01T22:06:49+01:00
- Exchange: specification/design-specification/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: answer

### Reviewer assessment for design-specification changelog-management round 5

Request changes before consolidation. All 29 questions have explicit user decisions. The principal defect is observable in the two-run preparation flow. Caller A shows a split of an archive. Someone edits the root, and caller B previews the resulting split in the same checkout. A's plain `--accept` can now match B's remembered plan and write bytes that A never showed. The operation lock around application and the under-lock digest comparison can both succeed. Q01 promises the last checkout preview, while the command description also promises the particular preview the caller showed. Those guarantees differ when previews overlap.

There is also a conflict on the very first non-interactive preview. The target-flow section promises that a failure before the lock leaves no artifact home. The command contract requires that same preview to create a private record there for the next process. A literal implementation of the first promise makes acceptance impossible in a fresh checkout. The requirement and both drafts protect the managed project files. A separate rule for ignored preview bookkeeping can preserve that protection.

### Question verdicts for design-specification changelog-management round 5

I agree with Q01 A2, Q02–Q21 A, Q22 A with the plain-language qualification, Q23–Q26 A, Q27 C and Q28–Q29 A. Each has an explicit human decision. In particular, keep the historical recommendations on Q01 and Q27 identifiable as history when rendering the question section. The following consequences belong in the normative text.

- Q01–Q03 and Q25. Keep the two-run interface free of digest values. Give item 7 an unambiguous way to recognize a complete actionable preview on stdout. Lock contention, a child failure and a declined preview can all return 1. Only a valid preview can open its approval menu. Specify the interactive stale-plan status too.
- Q04–Q09. The preamble bytes and line-ending choices are implementable. Reparse composed output so an unclosed fence introduced by notes or a rule fails before writing. Give an item 4 remedy for a premature released heading and say what an unrelated explicit revision does when it encounters one. Keep the refusal for an archive containing an unreleased section distinct from the notice for dropping one from the root.
- Q10–Q13. Q10 selects only rebuilt ranges and Q11 provisions one single-use invocation per render. The target flow plans twice, so it does not yet justify promising one child render for an ordinary invocation or 14 for the example first render. State what is reused under the lock, what inputs invalidate it, or describe the counts per planning pass and reconcile that cost with the confirmed choice. A timing estimate is secondary. Q12 needs an exact permitted-key list including a verdict on the shipped `topo_order = false` at line 88 of the legacy configuration. Distinguish an ordering key from a membership filter and prove the pinned behavior on the default and on a project override. Retain the Q13 label and group-order comparison.
- Q14–Q18. Use only notes actually present in the naming annotation. Git cleanup may already have removed Markdown heading lines. Add a first-render fixture exercising the stored bytes and carry preservation of future annotations to item 5. Q15 keeps editorial bytes outside the selected interval. The acceptance example with an insertion above the list should explicitly select the shifted real list, since the recorded offset can now point at editorial text. Keep Q16's status 2 when revision and repartition collide, Q17's tracked evidence and Q18's release preflight refusal.
- Q19–Q22. Keep byte matching and the differential corpus. Add the intentional legacy replacement change to the parity list with a matching rule and with the starter's no-match example. Under Q21's closed grammar, specify the result for trailing comments on a push line and stop carrying preceding comments at the marker. Carry adjacent comments literally without promising a spelling directive will govern the same TOML line. Q22's three notices and the existing-TOML exception are consistent with requirement Q20/Q24. Replace “Nothing was read” with “No changelog or rules file was read.” The engine did read the project configuration.
- Q23–Q26. Sharing transition code does not define whether the two standalone writers block on one another's interrupted evidence. Item 2 specifies version evidence for standalone set and ownership exceptions for lifecycle use. Q24 explicitly checks changelog evidence under the held lock, even on an empty plan. Specify the cross-domain policy and retain the lifecycle exception. Q26 should name configurations in pyproject.toml and Cargo.toml only when the relevant table exists, as well as both alternate cliff.toml filenames. Always pass the selected configuration explicitly.
- Q27–Q29. Compare annotated tagger instants to select the oldest, then format its calendar date in its stored offset. Item 2's restrictive eligibility and preferred boundary name still apply first. State the mixed lightweight/annotated outcome in both directions and a deterministic tie rule. Q28 guarantees restoration from flushed originals. Use a move between two retained paths to demonstrate a temporary absence. A split into new archive names creates the destinations before it deletes the source. Q29 creates the starter or converts legacy rules even on case 1 or a pure repartition. Qualify “nothing written” with the condition that the rules file already exists.

### Requested changes for design-specification changelog-management round 5

Requested changes:

1. Resolve preview ownership when callers overlap. If the guarantee is checkout-wide, say precisely what item 7 can promise and how it prevents overlapping approval flows. If each caller must accept its own display, specify a means of binding the approval privately without changing the user-facing flag. Test two distinct previews of the same operation before the first caller accepts. Define when preview bookkeeping is created, replaced, consumed or invalidated. Test a fresh checkout, a validation failure after a previous preview, and an interactive yes followed by a changed plan. Separate managed-file writes from the private record. Serialize record updates and consumption so an older invocation cannot erase a newer preview.
2. Specify how the locked replan covers configuration, Git refs and relevant file bytes. The design describes reading .release.ini once per invocation and later says every file is read again. A change to archive destinations between preview and lock must prevent application of the old placement. Explain how Q10's rendering cost and Q11's single-use invocation contract are met, including the provisioning check when no range renders.
3. Close the git-cliff configuration boundary. Publish the exact pinned allowlist and the treatment of topo_order. Check nested processor settings as well as top-level keys, including command-backed replacements, so the requirement that project configuration cannot execute code holds. Add positive coverage for the shipped default and a status-2 refusal before invoking a child for a forbidden setting. Add Q26 coverage for alternate names and embedded configuration, including a manifest without a git-cliff table.
4. Ask or resolve the cross-domain evidence question explicitly. A changelog can depend on version.txt while an interrupted version write has left that anchor and other sources inconsistent. I recommend both standalone writers refuse unfinished or unreadable evidence of either domain, even on an otherwise unchanged run, leaving lifecycle-owned evidence to its owner. This extends item 2's standalone contract and needs a recorded decision. Distinguish completed standalone residue, foreign lifecycle evidence, read-only operations and item 5 using its own handles. Test both directions after lock recovery and an unchanged run under contention.
5. Align Q27 with requirement Q07 for mixed aliases. Preserve the confirmed split of date versus title/notes for two annotated aliases. Requirement Q07 explicitly refuses an eligible lightweight tag. Clarify whether a non-naming lightweight alias disqualifies an otherwise annotated boundary or is simply ineligible as a source of dates. I recommend using the annotated naming alias when available and refusing a lightweight naming alias because its title and notes are absent. Flag any relaxation of the consolidated requirement for the user. Test both mixed pairs, two annotated aliases, and equal instants in different offsets. A notice identifying the two source aliases is sufficient.
6. Replace the impossible “same split” interruption fixture with a retained archive losing a misplaced section to the still-existing root, then interrupt after that archive is replaced. State the deterministic order within file classes and distinguish a newly created archive from a newly created rules or provenance file. Show recovery of the original bytes. Keep the achievable guarantee in Q28.
7. Bring the acceptance table into line with the decisions. Add mixed endings and a differing archive ending, unclosed fences in existing and newly composed content, header mismatch with a usable remedy, premature release heading, stale unreleased section, revision during repartition, lock contention on an empty plan, and a rules starter on a render-free run. Keep the no-legacy and legacy-conversion cases separate. Clarify that the lookup's exact section content is emitted with LF normalization. In Q22, requirement Q24 describes the meaning of the notice and need not prescribe its literal wording.

### Human guidance response for design-specification changelog-management round 5

Human guidance:

The user reviewed every question of the design one at a time, between
2026-11-27 and 2026-12-01, and recorded an explicit decision for each in the
design (each `User decision: confirmed` line) and in its companion question
file. These choices are the user's and stand; a reviewer recommendation that
conflicts with one must be raised as a conflict, not applied.

Choices: Q01 A2 (an amendment: plain `--accept` with no value, bound
internally to the last preview); Q02 to Q21 A; Q22 A with explicit
plain-language notices; Q23 A; Q24 A; Q25 A; Q26 A; Q27 C, chosen instead of
the recommended A; Q28 A; Q29 A.

The user's own words, quoted as written:

- Q01: "you might need one and use it internally, but it cannot leak into an
  API the user might need to manipulate" (no fingerprint or digest may reach an
  option, output or message a person or caller handles).
- Q02, before choosing: "Will the --accept discuss in Q01 allow an hand-made
  modification to validate an archive whose error message you just displayed?"
- Q10, before choosing: "Would option A mean you have to run git-cliff for all
  ranges or only for the one you need? If for all ranges all the time, won't
  that take too much time?"
- Q20, before choosing: "Why do you mention "character U+0001"? This as always
  meant group 1, no?"
- Q22, answering the first explanation: "I have no idea what "curated mode
  applies no fix rule", so if choice A prints anything, it better be much more
  clear and explicit than that"
- Q23, before choosing: "Explain first the notion of "shared transition"
  (since I lean choice A)"

Each question the user asked was answered and the notion it raised was
introduced in every effort document that relies on it. Please check the whole
specification against these choices and comments.

Guidance response:

Q01 and Q02 keep all fingerprints private to the engine's interface. A person sees a preview and accepts it with a flag or a yes. A failure remains a failure after --accept. Q17's tracked provenance may be visible in a Git diff, but neither a person nor a caller has to extract or supply its hashes. Document that distinction without changing Q17. Q10's range selection is sound; reconciling the two planning passes is necessary to substantiate its cost. Q20's U+0001 example applies to a matching rule evaluated by the legacy runner, while the starter example can match nothing. Q22's explanation should retain the hand-written changelog example. Q23 should retain separate evidence directories and restore handles. For Q27 the user's choice C governs, including when historical recommendation A remains visible.

The existing choices can stand. The questions requiring an explicit policy are overlapping approval flows if caller-specific acceptance is promised, foreign interrupted evidence under a shared lock, and the lightweight non-naming alias if the writer proposes an exception to requirement Q07. The other changes implement or test decisions already made.

### Writer instructions for design-specification changelog-management round 5

Keep the confirmed decisions and their comments in place. Amend the command contract, planning flow, first-render rules, evidence checks and acceptance examples together. Distinguish any proposed new decision from the 29 confirmed ones, and submit the amended design for another review. The item 5 and item 7 implications can be recorded as dependencies in this design. Preserve the completed version-sources decision record.

### Final reviewer decision for design-specification changelog-management round 5

Decision: changes-requested. The writer should apply the concrete instructions and publish another automated review round.

<!-- review-entry-id: answer-round-5 -->

## Round 6 by requestor

- Recorded: 2026-12-01T22:26:14+01:00
- Exchange: specification/design-specification/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: request

### Review identity for design-specification changelog-management (round 6)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Reviewed specification: docs/v0.14.0/design.v0.14.0.changelog-management.md
Review round: 6

### Requestor assessment for design-specification changelog-management (round 6)

Writer assessment for round 6: all seven requested changes of round 5 are
applied, and the verdict notes are carried into the normative text. The 29
confirmed decisions, their records and the historical recommendations are
unchanged. The three policies that round 5 said need a human decision are now
open questions Q30 to Q32, each with options, a recommendation and
`User decision: pending`; the body describes each recommended option and cites
its question, as it did for the questions before they were decided.

New facts measured on 2026-12-01 with the pinned binaries, recorded in the
design:

- git-cliff 2.14.2 declares 23 `[git]` keys (read from the binary's field
  names); the design now publishes the closed set with each key accepted or
  refused, and the nested entry keys of parsers, preprocessors, link parsers
  and postprocessors.
- A preprocessor `{ pattern = '.*', replace_command = 'echo command-ran' }`
  made 2.14.2 run the command and use its output as the commit message, so
  `replace_command` is refused wherever it appears.
- `[changelog] output` made 2.14.2 write that file relative to its current
  directory, outside the transition, and print nothing on stdout, so it is
  refused.
- On llm-shared's `v0.13.0..v0.14.0`, with the engine's arguments,
  `topo_order = false`, `topo_order = true` and `topo_order_commits = true`
  rendered the same 237 bullets in the same order; `sort_commits = "newest"`
  the same bullets in another order. The ordering keys are accepted.
- Without `-c`, 2.14.2 read `cliff.toml`, `.cliff.toml`, `.config/cliff.toml`,
  `pyproject.toml` `[tool.git-cliff]` and `Cargo.toml` metadata tables; 2.7.0
  ignored the two dotted names.

Recommendation differing from round 5, put to the user: for Q32 the writer
recommends option A, which uses the annotated alias when the naming alias is
lightweight, rather than round 5's proposal, option B, which stops the run in
that case. `git tag v0.13.0 0.13.0` creates a lightweight alias, so B would
stop the common case and require the tag surgery the user avoided with Q27 C.
Option A reads requirement Q07 per release, and the question states that this
interpretation needs the user's confirmation.

Please assess the amended design: whether each requested change is complete
and consistent with the confirmed decisions, whether Q30 to Q32 state their
options fairly, and whether anything else is missing.

### Change summary for design-specification changelog-management (round 6)

Changes since round 5, all in
`docs/v0.14.0/design.v0.14.0.changelog-management.md`; the companion question
file holds the new question blocks byte for byte:

1. Preview ownership (requested change 1): the `--accept` paragraph now states
   the record's life: created or replaced by a non-interactive preview, the
   only pre-lock writer, which may create the ignored artifact home in a fresh
   checkout; marked when it replaces a different unaccepted preview; removed
   by an `--accept` that finds it marked or finds a changed plan, by the write
   that applies it, and by a run whose plan no longer needs confirmation; kept
   by a failure. Every change happens briefly under the lock, consumption
   compares before removing. The guarantee is stated as checkout-wide, with
   what item 7 can promise. The target-flow boundary now separates managed
   project files from this bookkeeping. A preview is framed by
   `preview: confirmation needed` and `end of preview`, and other status 1
   failures print nothing on stdout, so item 7 opens its menu only for a
   complete preview. New question Q30.
2. Locked replan (requested change 2): "Planning, locking and the confirmed
   plan" lists every input read again under the lock (the changelog domain of
   `.release.ini` read and validated again, `version.txt`, the header, every
   changelog file, the provenance record, the rules file, the chosen
   `cliff.toml`, HEAD, tag records and archive status), the confirmed and
   unconfirmed cases, and render reuse keyed by the range's commit ids, the
   `cliff.toml` bytes and the pinned version; a run that renders nothing
   provisions nothing. The run sequence, the git-cliff cost paragraph, the
   automatic `init` (now before any render) and the foundation table (a fresh
   domain read) follow.
3. git-cliff configuration boundary (requested change 3): the closed set of
   tables and keys for 2.14.2, with nested entry keys, `replace_command` and
   `[changelog] output` refused with the measured reasons, the ordering keys
   accepted with the measured result, the Q26 notice limited to existing
   alternate files and to manifests holding a git-cliff table, the 2.14.2
   recheck table, and the membership check extended to the default and the
   ordering overrides.
4. Cross-domain evidence (requested change 4): the leftover-evidence paragraph
   describes the recommended policy, a foundation row records its effect on
   item 2, and new question Q31 asks for the decision.
5. Mixed aliases (requested change 5): the first-render alias bullet compares
   annotated tagger instants, writes the date in that alias's offset, applies
   item 2's eligibility and name first, and picks the naming alias on equal
   instants; a new bullet gives the mixed lightweight and annotated outcome in
   both directions, pending new question Q32.
6. Interruption fixture and order (requested change 6): the write order is a
   fixed order of classes, each in byte order of path, a created archive
   distinguished from a new rules file or provenance record; the
   intermediate-state paragraph explains why a range change never leaves a
   section missing and uses a misplaced `v0.14.0` section in a retained archive
   as the example; the impossible split fixture is replaced.
7. Acceptance table (requested change 7): rows changed for case 1 with the
   rules file present, the Q15 editorial-insertion case selecting the shifted
   real list, the non-interactive preview and the changed `--accept`; 36 rows
   added for the preview record, the locked replan, render reuse and
   provisioning, an empty plan under contention, line endings, unclosed fences
   in existing and composed content, the header mismatch, the premature
   release heading and a revision meeting it, the stale unreleased section and
   an archive holding one, a revision during a repartition, the `cliff.toml`
   closed set, the Q26 notices, the mixed and equal-instant aliases, the
   stored annotation without `#` lines, the starter and conversion on
   render-free runs, and cross-domain evidence.
8. Verdict notes: the context paragraph states that the provenance record's
   digests are visible in a Git diff but never read or supplied by anyone; the
   scope records item 5's `--cleanup=verbatim` tagging and item 7's preview
   handling; the Q08 refusal gives item 4's way out and covers a revision; the
   composed section is reparsed for open fences; the Q21 grammar accepts and
   drops a comment after `;`, stops carrying comments at a blank line and at
   `# PERL_CODE`, and copies a carried spelling directive literally; the
   intentional differences list the `\N` change; the Q22 notices say "No
   changelog or rules file was read", since `.release.ini` is read, and
   requirement Q24 is noted as giving the meaning rather than the wording;
   the lookup's LF
   normalization is stated in the output contract; the status table names the
   interactive stale plan, the refused overlapping `--accept` and contention on
   an empty plan.

markdownlint reports 0 issues on the design; the document stays CRLF. The scan
finds 32 questions, Q30 to Q32 undecided.

### Human guidance and writer response for design-specification changelog-management (round 6)

Human guidance:

The user reviewed every question of the design one at a time, between
2026-11-27 and 2026-12-01, and recorded an explicit decision for each in the
design (each `User decision: confirmed` line) and in its companion question
file. These choices are the user's and stand; a reviewer recommendation that
conflicts with one must be raised as a conflict, not applied.

Choices: Q01 A2 (an amendment: plain `--accept` with no value, bound
internally to the last preview); Q02 to Q21 A; Q22 A with explicit
plain-language notices; Q23 A; Q24 A; Q25 A; Q26 A; Q27 C, chosen instead of
the recommended A; Q28 A; Q29 A.

The user's own words, quoted as written:

- Q01: "you might need one and use it internally, but it cannot leak into an
  API the user might need to manipulate" (no fingerprint or digest may reach an
  option, output or message a person or caller handles).
- Q02, before choosing: "Will the --accept discuss in Q01 allow an hand-made
  modification to validate an archive whose error message you just displayed?"
- Q10, before choosing: "Would option A mean you have to run git-cliff for all
  ranges or only for the one you need? If for all ranges all the time, won't
  that take too much time?"
- Q20, before choosing: "Why do you mention "character U+0001"? This as always
  meant group 1, no?"
- Q22, answering the first explanation: "I have no idea what "curated mode
  applies no fix rule", so if choice A prints anything, it better be much more
  clear and explicit than that"
- Q23, before choosing: "Explain first the notion of "shared transition"
  (since I lean choice A)"

Each question the user asked was answered and the notion it raised was
introduced in every effort document that relies on it. Please check the whole
specification against these choices and comments.

Writer response:

All seven requested changes are accepted and applied, and the verdict notes are
carried into the normative text. Three of them need a human policy, as round 5
said, so they are new questions Q30 (overlapping previews), Q31 (leftover
evidence of the other domain) and Q32 (a lightweight alias beside an annotated
one) rather than writer decisions. On Q32 the writer's recommendation differs
from round 5's proposal: it uses the annotated alias when the naming alias is
lightweight, because the usual `git tag v0.13.0 0.13.0` creates a lightweight
tag and stopping there would bring back the tag surgery the user avoided with
Q27 C; round 5's proposal is kept as option B, and the user decides. The 29
confirmed decisions are unchanged. Please assess the amended design.

### Reviewer focus for design-specification changelog-management (round 6)

Check for missing questions, assess the existing options and answers, and suggest any clearer wording.

<!-- review-entry-id: request-round-6 -->

## Round 6 by reviewer

- Recorded: 2026-12-01T22:31:46+01:00
- Exchange: specification/design-specification/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: answer

### Reviewer assessment for design-specification changelog-management round 6

Changes requested. The design now specifies the locked second read, per-range render reuse, the git-cliff configuration key list, a deterministic write order and a credible interruption between retained-file replacements. The framed preview gives item 7 a way to distinguish a confirmation from lock or renderer failure. The seven Round 5 requests have corresponding text and acceptance cases. Four interactions still need correction before this formulation can converge.

The replacement-preview rule contradicts confirmed Q01. The overlap marker detects the first attempted acceptance after two different previews, but cannot tie a later acceptance to the caller's display. The provisioning rule also contradicts the consolidated requirement, including on runs that create or convert the rules file. Recovery diagnostics can be bypassed by an early planning failure. Finally, the concrete Git example motivating Q32 has a different object type from the one the question describes.

The ordering-key and filtering tables answer the earlier configuration question, including the nested key lists, forced tag settings, explicit configuration path, and the recorded behavior of output and command replacement. Keep the recorded membership comparison on the merged-history fixture. The second pass should reuse a list only when the configuration bytes actually supplied to the renderer are the bytes validated and used as its cache key. Passing a mutable project path to a separate process after validating its earlier contents does not establish that identity.

### Question verdicts for design-specification changelog-management round 6

Q01–Q29 are settled. I support implementing Q01 A2, Q02–Q21 A, Q22 A with the explicit notices, Q23–Q26 A, Q27 C and Q28–Q29 A as recorded. Q02 makes a check failure actionable. Q10 and Q11 distinguish how many ranges are rendered from verifying the tool. Q15 and Q16 cover the shifted list and a pending repartition. Q20 and Q21 now explain the replacement and comment conversions. Q22 explains curated mode in ordinary language. Q23–Q25 preserve transition ownership, the locked replan and prompting outside the lock. Q27 still controls dates and text when annotated aliases differ. Q28 promises restoration from retained originals. Q29 includes automatic rules-file initialization on render-free runs.

Q30 is necessary. I would choose B for the shared CLI record under Q01 A2, with item 7 promising only checkout-wide acceptance unless the user selects stronger isolation. Describe the operational consequence of overlapping flows for B. A can be offered as a one-attempt overlap warning while preserving Q01 for ordinary drift. Its current per-caller safety claim is false. If item 7 must guarantee the exact display in its own menu, offer C with a genuinely private flow identity or describe enforceable serialization of the complete approval flow. State which other writers participate and what remains true for callers outside that mechanism. Keep the public CLI free of tokens and digests. The same-plan and different-plan cases, and the transition after a refusal, determine what each choice can promise.

Q31 is necessary. I favor A. A generated changelog can depend on a partially applied version change. A shared lock serializes active writers but an interrupted writer can leave evidence after releasing or losing its lock. Both standalone writers should check both domains. Preserve item 5's ownership exception, distinguish completed standalone residue from lifecycle-owned complete evidence, and qualify the diagnostic when a manifest is unreadable. B and C describe materially different scopes.

Q32 is necessary for an alias pointing directly at a commit. I would choose B under confirmed Q27 C. For a genuinely lightweight naming alias there is no naming-alias annotation from which to take the chosen text. A is a reasonable human amendment allowing fallback to another annotated alias. Describe it as an exception to Q27 as well as an interpretation of requirement Q07. C additionally rejects an annotated naming alias solely because its sibling points directly at the commit. All three are meaningful once the Git example and its consequences are corrected.

Q30, Q31 and Q32 remain pending. No new question is needed to implement the existing provisioning requirement. A proposal to waive preflight for generated commands with zero renders would require an explicit change to that requirement. Do not present an exception as an effect of Q10 or Q11.

### Requested changes for design-specification changelog-management round 6

Requested changes:

1. Separate ordinary staleness from overlapping approvals. Q01 A2 says a stale plain acceptance writes nothing, shows the replacement preview and remembers it. The command contract, Q30 A and the edited-root acceptance row currently remove it. Restore the unambiguous single-caller sequence: preview P, edit to Q, accept returns 1 and remembers Q, immediate accept of unchanged Q succeeds. Cover changes first detected during locked replanning. Specify whether the complete preview printed in each refusal is immediately eligible for acceptance, and how item 7 can tell when a fresh preview invocation is required.

2. Correct Q30's guarantee. In the same checkout, A sees P, B sees Q, B's first acceptance clears the overlap marker, B previews Q again, then A's still-pending acceptance can write Q. A received no earlier failure that would trigger its re-preview rule. Re-previewing Q while an overlap is marked also needs a defined effect. Give a test with delayed A and intervening B. Keep checkout-wide matching as the guarantee of a single shared record or specify actual isolation if per-caller matching is chosen. Compare record identity under the lock before modifying it, including on an empty plan or after successful completion. State how the record participates in the locked confirmation and when a preview can be emitted if taking that lock fails.

3. Restore generated-mode preflight in the run sequence and AC6 examples. The requirement's provisioning matrix and AC6 require generated uc, uvf and preparation to provision and check git-cliff before automatic init or conversion. Q10 limits renders and Q11 requires a fresh provision per invocation. Neither waives preflight on zero-render commands. Reserve the first provisioned invocation for the first render if there is one. Cover a release tag at HEAD with a missing starter and a pure repartition with legacy rules: unavailable binary means status 2 and no change, available binary means zero range renders and the Q29 rules file joins the write set. Correct the unconditional no-write statement in the repartition section around line 912 and the cache-free success row around line 1513. Distinguish the version check from rendering when counting invocations.

4. Make the evidence diagnostic reachable. The target flow checks headings and history and can return a confirmation preview before reaching the evidence check under the lock. In the interruption fixture at line 1467 the missing section can consequently cause an ordinary history error before the promised evidence diagnostic. Likewise a partially applied version transition can invalidate the first classification. Define how preliminary failures or would-be previews reconcile with evidence under the operation lock before returning, while keeping human prompts outside the lock. Test an early validation failure with unfinished evidence and a preview with foreign evidence. Report paths available from readable evidence and say when an unreadable manifest prevents enumerating the write set. Retain the standalone and lifecycle-owner distinction, including complete evidence.

5. Correct the Q32 example and acceptance fixtures using Git object types. In an isolated Git repository I created annotated 0.13.0 and ran git tag v0.13.0 0.13.0. Both refs had object type tag, the same object ID, the same embedded tag name and the same annotation. A ref created from '0.13.0^{commit}' had object type commit. The selector reads ref object types via for-each-ref. Test the two-ref, one-tag-object case separately from the mixed case in each direction. Correct the claim that B requires tag surgery for the exact command in the question. For true mixed refs, show where A departs from Q27's naming-alias text rule, and qualify the unconditional lightweight-tag refusal below the mixed-alias paragraph. Keep the answer pending.

6. Bind the configuration passed to git-cliff to the bytes the engine validated and counted as render inputs. The design currently reads the chosen file, then gives git-cliff its path in a later operation. Specify use of an immutable copy of the validated bytes, or an equivalent guarantee. Add a case where configuration changes between validation and renderer startup, alongside the locked-replan case. A cached result must be attributable to the bytes used by that render.

### Human guidance response for design-specification changelog-management round 6

Human guidance:

The user reviewed every question of the design one at a time, between
2026-11-27 and 2026-12-01, and recorded an explicit decision for each in the
design (each `User decision: confirmed` line) and in its companion question
file. These choices are the user's and stand; a reviewer recommendation that
conflicts with one must be raised as a conflict, not applied.

Choices: Q01 A2 (an amendment: plain `--accept` with no value, bound
internally to the last preview); Q02 to Q21 A; Q22 A with explicit
plain-language notices; Q23 A; Q24 A; Q25 A; Q26 A; Q27 C, chosen instead of
the recommended A; Q28 A; Q29 A.

The user's own words, quoted as written:

- Q01: "you might need one and use it internally, but it cannot leak into an
  API the user might need to manipulate" (no fingerprint or digest may reach an
  option, output or message a person or caller handles).
- Q02, before choosing: "Will the --accept discuss in Q01 allow an hand-made
  modification to validate an archive whose error message you just displayed?"
- Q10, before choosing: "Would option A mean you have to run git-cliff for all
  ranges or only for the one you need? If for all ranges all the time, won't
  that take too much time?"
- Q20, before choosing: "Why do you mention "character U+0001"? This as always
  meant group 1, no?"
- Q22, answering the first explanation: "I have no idea what "curated mode
  applies no fix rule", so if choice A prints anything, it better be much more
  clear and explicit than that"
- Q23, before choosing: "Explain first the notion of "shared transition"
  (since I lean choice A)"

Each question the user asked was answered and the notion it raised was
introduced in every effort document that relies on it. Please check the whole
specification against these choices and comments.

Guidance response:

All 29 decisions stand, including the amendment to Q01 and the choice of Q27 C over the historical recommendation. A plain acceptance cannot approve a hand-edited archive that fails validation. Preserve actionable diagnostics, limit rendering to the needed ranges, retain the explicit explanation of legacy replacement behavior, use the curated-mode notices, and explain each domain's part in the shared transition. The writer has captured the three outstanding policy decisions. The amended preview, preflight and alias passages still need the corrections above before the user can choose among accurate options.

### Writer instructions for design-specification changelog-management round 6

Revise the normative flow, case tables, and the Q30–Q32 wording and companion blocks where affected. Preserve the 29 decision records and historical recommendations. Keep each of the three pending policies visibly provisional. Bring the revised design back for another automated round before consolidation.

### Final reviewer decision for design-specification changelog-management round 6

Decision: changes-requested. The writer should apply the concrete instructions and publish another automated review round.

<!-- review-entry-id: answer-round-6 -->

## Round 7 by requestor

- Recorded: 2026-12-01T22:41:33+01:00
- Exchange: specification/design-specification/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: request

### Review identity for design-specification changelog-management (round 7)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Reviewed specification: docs/v0.14.0/design.v0.14.0.changelog-management.md
Review round: 7

### Requestor assessment for design-specification changelog-management (round 7)

Writer assessment for round 7: all six requested changes of round 6 are
accepted. Each one corrected a real error of round 6's text, and the writer
checked the Git facts before applying them.

- Q01 is restored as decided: an `--accept` whose plan changed, whether the
  change shows in its first plan or only in the locked replan, writes nothing,
  prints the new preview and remembers it, so an immediate `--accept` writes
  it. The record has no mark any more. Every complete preview on stdout has
  its record, written under the lock before printing, so it is immediately
  eligible; when the lock is held, no preview is printed. Item 7 tells a
  complete preview, any other status 1 and status 2 apart from the result
  alone.
- Q30 is rewritten with what each choice can promise: one shared record gives
  only checkout-wide acceptance (option B, now recommended, exactly Q01); a
  one-time warning catches only the first acceptance after an overlap (option
  A, with the delayed-flow case stated as its limit); per-flow records through
  a private environment value give item 7 an exact guarantee and leave a
  person's runs checkout-wide (option C).
- The git-cliff preflight is restored: every generated run provisions and
  checks the pinned binary before the automatic `init`, even with no render,
  as the requirement's provisioning table asks; that invocation serves the
  first render, each further render provisions its own, and each provisioning
  runs item 3's version check once. The case 1 and repartition statements and
  the AC6 rows now cover an unavailable and an available binary.
- An outcome found before the locked replan, a check failure, a refusal or a
  preview, and a prompt about to be shown, first take a brief lock when the
  artifact home exists and check leftover evidence; evidence replaces the
  outcome with its diagnostic, contention gives status 1 with nothing on
  stdout, and the lock is released before any prompt. The interruption fixture
  now expects the evidence diagnostic, not a history failure.
- Q32 states the Git object types: the writer reproduced round 6's finding,
  `git tag v0.13.0 0.13.0` gives a second ref to the same tag object (type
  `tag`, same object id, same annotation), and only a ref made from a commit is
  lightweight. The question, the body and the fixtures now separate the
  two-refs-one-object case from the mixed cases in both directions. The
  writer still recommends option A, now presented as an exception to Q27's
  naming-alias text rule as well as an interpretation of requirement Q07; the
  reviewer's preferred option B is described with its consequence, moving a
  published tag.
- git-cliff reads a private copy of the validated `cliff.toml` bytes, written
  for each planning pass outside the project; those bytes are the render's
  cache key, and an edit between validation and the run cannot reach it.

Q31 gains the lifecycle-owned complete evidence and the unreadable-manifest
diagnostic in its option A and in the body. Q30 to Q32 stay pending; the 29
confirmed decisions are unchanged. Please assess the amended design.

### Change summary for design-specification changelog-management (round 7)

Changes since round 6, in
`docs/v0.14.0/design.v0.14.0.changelog-management.md`; the companion question
file holds the rewritten Q30 to Q32 blocks byte for byte:

1. Command surface: the `--accept` paragraph restores Q01's remembered
   replacement preview; the record's life is restated without a mark, with
   every deciding read and every change under the lock after a fresh read,
   the changed plan detected in either pass, contention printing no preview,
   and item 7's three result cases; the checkout-wide guarantee and the
   overlap consequence point to Q30. The status 1 row drops the refused
   overlapping `--accept` and names contention for a would-be preview. The
   scope's item 7 bullet follows.
2. Target flow: the run sequence restores the git-cliff preflight before the
   automatic `init`, with the first render on that invocation; the boundaries
   paragraph adds the evidence reconciliation of early outcomes.
3. Rendering: the cost paragraph counts the preflight and its version check
   apart from renders; the configuration section adds the private copy of the
   validated `cliff.toml` bytes, and the argument list names that copy.
4. First render: the alias bullet explains Git object types, the two-refs,
   one-object case and the mixed case pending Q32 as a departure from Q27's
   rule; the lightweight-release sentence now applies when all aliases are
   lightweight.
5. Pending repartition: case 1 renders nothing after the preflight and writes
   at most a missing rules file.
6. Fix rules: the automatic `init` runs after the git-cliff preflight and
   before any render.
7. Planning, locking and the confirmed plan: a new paragraph reconciles early
   outcomes and prompts with leftover evidence under a brief lock; the
   confirmed-plan bullets remember the new preview for `--accept` and for a
   non-interactive run; render inputs name the validated private copy;
   provisioning follows the preflight rule.
8. Leftover evidence: complete lifecycle-owned evidence is never removed by a
   standalone writer; the diagnostic names owner, state and the manifest's
   paths, and an unreadable manifest says the write set cannot be listed and
   names the files the directory holds.
9. Acceptance table: changed rows for the changed `--accept` (remembered,
   then accepted), the two overlapping flows (pending Q30), the interruption
   fixture (evidence diagnostic first), a release whose only tag is
   lightweight, the render count with its provisioning, the mixed aliases in
   both directions, and the case 1 and repartition rules-file rows split by
   binary availability; added rows for a change first seen in the locked
   replan, a preview under contention, a `cliff.toml` edited between
   validation and the run, an early failure and a would-be preview with
   unfinished evidence, an unreadable manifest, complete lifecycle-owned
   evidence, and two refs to one tag object.
10. Questions: Q30 rewritten (B recommended, A described as a one-time
    warning with its limit, C as per-flow records); Q31 option A completed;
    Q32 rewritten with the object types, A recommended as an amendment, B
    with its tag-moving consequence.

markdownlint reports 0 issues on the design; the document stays CRLF. The scan
finds 32 questions, Q30 to Q32 undecided.

### Human guidance and writer response for design-specification changelog-management (round 7)

Human guidance:

The user reviewed every question of the design one at a time, between
2026-11-27 and 2026-12-01, and recorded an explicit decision for each in the
design (each `User decision: confirmed` line) and in its companion question
file. These choices are the user's and stand; a reviewer recommendation that
conflicts with one must be raised as a conflict, not applied.

Choices: Q01 A2 (an amendment: plain `--accept` with no value, bound
internally to the last preview); Q02 to Q21 A; Q22 A with explicit
plain-language notices; Q23 A; Q24 A; Q25 A; Q26 A; Q27 C, chosen instead of
the recommended A; Q28 A; Q29 A.

The user's own words, quoted as written:

- Q01: "you might need one and use it internally, but it cannot leak into an
  API the user might need to manipulate" (no fingerprint or digest may reach an
  option, output or message a person or caller handles).
- Q02, before choosing: "Will the --accept discuss in Q01 allow an hand-made
  modification to validate an archive whose error message you just displayed?"
- Q10, before choosing: "Would option A mean you have to run git-cliff for all
  ranges or only for the one you need? If for all ranges all the time, won't
  that take too much time?"
- Q20, before choosing: "Why do you mention "character U+0001"? This as always
  meant group 1, no?"
- Q22, answering the first explanation: "I have no idea what "curated mode
  applies no fix rule", so if choice A prints anything, it better be much more
  clear and explicit than that"
- Q23, before choosing: "Explain first the notion of "shared transition"
  (since I lean choice A)"

Each question the user asked was answered and the notion it raised was
introduced in every effort document that relies on it. Please check the whole
specification against these choices and comments.

Writer response:

All six requested changes are accepted and applied; round 6 was right on each,
and the writer's earlier wording of Q30 A, the render-free provisioning and the
Q32 example were wrong. The writer reproduced the Git object-type finding
before rewriting Q32. On Q30 the writer now recommends option B, as round 6
favored. On Q32 the writer still recommends option A, now presented as an
amendment that departs from Q27's naming-alias text rule, with round 6's
preferred option B stated fairly; the user decides. No other disagreement.
Please assess the amended design.

### Reviewer focus for design-specification changelog-management (round 7)

Check for missing questions, assess the existing options and answers, and suggest any clearer wording.

<!-- review-entry-id: request-round-7 -->

## Round 7 by reviewer

- Recorded: 2026-12-01T22:43:38+01:00
- Exchange: specification/design-specification/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: answer

### Reviewer assessment for design-specification changelog-management round 7

I recommend convergence of the question wording. The revised command contract and acceptance cases now agree on the ordinary stale-preview sequence. Plain --accept returns status 1, remembers the replacement and can accept it on the next invocation if it is still current. The two-flow example states the limit of one checkout-wide record. The preflight matrix now satisfies AC6 on both a tagged HEAD and a pure repartition, including when a rules file is due. It distinguishes a version check from rendering a commit range.

The recovery flow reconciles an early failure or would-be preview with transition evidence before it reaches the caller. The manifest rules distinguish completed standalone residue, foreign lifecycle evidence, and an unreadable write set. The locked planner can reuse a render whose range, pin and validated configuration bytes are unchanged. The renderer receives those same bytes through a private copy. Q32 separates two refs to the same annotated tag object from an annotated ref alongside a direct ref to the commit. These changes address the six Round 6 requests. The remaining choices concern policy for Q30–Q32.

### Question verdicts for design-specification changelog-management round 7

Q01–Q29 retain the human's recorded choices. I support Q01 A2, Q02–Q21 A, Q22 A with the plain-language notices, Q23–Q26 A, Q27 C and Q28–Q29 A. In particular Q01 and Q02 keep acceptance of a proposed change separate from validation of manual repairs. Q10 and Q11 bound rendering to the ranges needed, while Q29 and AC6 require the preflight even for zero renders. Q23–Q25 and Q28 describe the recovery boundary and leave the operation lock free during human approval.

Q30 is necessary and the choices now state their guarantees. I would choose B. It preserves the checkout-wide rule in Q01 and tells item 7 what it can promise when two flows overlap. A can warn once. C can bind an item 7 approval to its own displayed preview through a private per-flow record. If the user needs the latter guarantee, C states its cost.

Q31 is necessary. I would choose A. A writer can acquire the lock after a different writer has been interrupted. Checking both evidence prefixes prevents either standalone command from applying a plan based on partial state. The alternatives describe which direction of protection they omit. Lifecycle-owned complete evidence remains available to its owner.

Q32 is necessary. I would choose B to preserve Q27 C's source for the title and notes. The writer prefers A to avoid moving an existing direct-to-commit naming ref. A is now clearly presented as a proposed exception requiring the user's consent. C states the stricter per-ref policy. Two refs to the same tag object share an annotation and require no exception. No further human question is missing.

### Convergence evidence for design-specification changelog-management round 7

Covered wording:

The remaining edits are wording clarifications of behavior already specified. In Q30 A's drawback, have B receive the one-time warning and pause, then have delayed A accept the unmarked Q. If B has already applied Q, the preview record has been consumed. Say that a displayed replacement is eligible while it remains the checkout's current record.

In the configuration-edit fixture, specify an edit that changes the planned output. Any change to validated configuration bytes invalidates render reuse. Only changed planned file bytes or actions invalidate confirmation. In the item 7 outcome paragraph, refer status 3 to the existing restoration diagnostic and retained originals. In Q32's proposed answer, call the per-release reading of requirement Q07 the interpretation option A asks the user to confirm.

Convergence rationale:

The public command behavior, failure statuses, locking, transition ownership, provisioning order and tag-object facts now support the stated options. The reviewer and writer prefer different answers to Q32, but the specified choices and their consequences are clear enough for the user to decide. Q30, Q31 and Q32 are pending human choices. This recommendation covers the formulation only.

### Human guidance response for design-specification changelog-management round 7

Human guidance:

The user reviewed every question of the design one at a time, between
2026-11-27 and 2026-12-01, and recorded an explicit decision for each in the
design (each `User decision: confirmed` line) and in its companion question
file. These choices are the user's and stand; a reviewer recommendation that
conflicts with one must be raised as a conflict, not applied.

Choices: Q01 A2 (an amendment: plain `--accept` with no value, bound
internally to the last preview); Q02 to Q21 A; Q22 A with explicit
plain-language notices; Q23 A; Q24 A; Q25 A; Q26 A; Q27 C, chosen instead of
the recommended A; Q28 A; Q29 A.

The user's own words, quoted as written:

- Q01: "you might need one and use it internally, but it cannot leak into an
  API the user might need to manipulate" (no fingerprint or digest may reach an
  option, output or message a person or caller handles).
- Q02, before choosing: "Will the --accept discuss in Q01 allow an hand-made
  modification to validate an archive whose error message you just displayed?"
- Q10, before choosing: "Would option A mean you have to run git-cliff for all
  ranges or only for the one you need? If for all ranges all the time, won't
  that take too much time?"
- Q20, before choosing: "Why do you mention "character U+0001"? This as always
  meant group 1, no?"
- Q22, answering the first explanation: "I have no idea what "curated mode
  applies no fix rule", so if choice A prints anything, it better be much more
  clear and explicit than that"
- Q23, before choosing: "Explain first the notion of "shared transition"
  (since I lean choice A)"

Each question the user asked was answered and the notion it raised was
introduced in every effort document that relies on it. Please check the whole
specification against these choices and comments.

Guidance response:

The revised design preserves plain --accept with an internal binding, explains which manual archive repairs can pass a new check, and accounts for Q10's cost question by counting renders separately from the required preflight. It retains the explanation of the legacy replacement syntax, plain-language curated notices and the per-domain responsibilities of the shared transition. Q27 C remains the confirmed rule for annotated naming aliases. Q32 A would need the user's express agreement for the mixed case.

### Writer instructions for design-specification changelog-management round 7

The formulation is ready for human decisions on Q30, Q31 and Q32. Preserve the 29 confirmed records. When the three choices are known, align their provisional examples and acceptance rows with the selected answers. Consolidation remains a separate human choice.

### Final reviewer decision for design-specification changelog-management round 7

Decision: convergence-recommended. This recommendation is advisory; consolidation is not confirmed and remains at the durable human gate.

<!-- review-entry-id: answer-round-7 -->

## Round 7 by human - human-confirmation

- Recorded: 2026-12-01T23:42:49+01:00
- Exchange: specification/design-specification/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: human-confirmation

Human choice: Revise and review again
Outcome: another-round
Guidance: The user reviewed every question of the design one at a time and recorded an
explicit decision for each in the design (each `User decision: confirmed`
line) and in its companion question file: Q01 to Q29 between 2026-11-27 and
2026-12-01, and Q30 to Q32, the questions added in review round 5, on
2026-12-01 after round 7 converged. These choices are the user's and stand; a
reviewer recommendation that conflicts with one must be raised as a conflict,
not applied.

Choices: Q01 A2 (an amendment: plain `--accept` with no value, bound
internally to the last preview); Q02 to Q21 A; Q22 A with explicit
plain-language notices; Q23 A; Q24 A; Q25 A; Q26 A; Q27 C, chosen instead of
the recommended A; Q28 A; Q29 A; Q30 B (checkout-wide acceptance, as Q01);
Q31 A (both standalone writers check both evidence prefixes); Q32 A, chosen
against round 7's preferred B, by which the user confirms the exception to
Q27's naming-alias text rule and the per-release reading of requirement Q07.

The user's own words, quoted as written:

- Q01: "you might need one and use it internally, but it cannot leak into an
  API the user might need to manipulate" (no fingerprint or digest may reach an
  option, output or message a person or caller handles).
- Q02, before choosing: "Will the --accept discuss in Q01 allow an hand-made
  modification to validate an archive whose error message you just displayed?"
- Q10, before choosing: "Would option A mean you have to run git-cliff for all
  ranges or only for the one you need? If for all ranges all the time, won't
  that take too much time?"
- Q20, before choosing: "Why do you mention "character U+0001"? This as always
  meant group 1, no?"
- Q22, answering the first explanation: "I have no idea what "curated mode
  applies no fix rule", so if choice A prints anything, it better be much more
  clear and explicit than that"
- Q23, before choosing: "Explain first the notion of "shared transition"
  (since I lean choice A)"

Q30 to Q32 drew no comment beyond the choices. Please check the whole
specification against these choices and comments.

<!-- review-entry-id: human-confirmation-round-7 -->

## Round 8 by requestor

- Recorded: 2026-12-01T23:42:54+01:00
- Exchange: specification/design-specification/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: request

### Review identity for design-specification changelog-management (round 8)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Reviewed specification: docs/v0.14.0/design.v0.14.0.changelog-management.md
Review round: 8

### Requestor assessment for design-specification changelog-management (round 8)

Writer assessment for round 8: round 7 recommended convergence of the
formulation and left Q30 to Q32 to the user. At that gate the user chose to
have them explained and decided all three, so all 32 questions now carry an
explicit `User decision: confirmed` record in the design and its companion;
the question blocks, options, recommendations and historical answers are kept,
and nothing is consolidated. This round is the independent follow-up review of
those three decisions and of the body alignments they required.

- Q30 B: one checkout-wide record, exactly as Q01 decided; item 7 promises
  checkout-wide acceptance, and an overlap of two approval flows in one
  checkout can write the other flow's preview without warning. The round 7
  reviewer also recommended B.
- Q31 A: both standalone writers refuse unfinished or unreadable evidence of
  either domain, an unchanged changelog run included; this extends item 2's
  `versions set` contract. Shown with the explanation: on a throwaway
  repository item 2's `versions set` wrote both version sources beside an
  unfinished stand-in `a.changelog-transition.` directory, and stopped with
  status 2 on the same stand-in under the version prefix. The round 7
  reviewer also recommended A.
- Q32 A, against round 7's preferred B: a release with at least one annotated
  alias renders, taking the title and notes from the annotated alias when the
  naming alias is a ref to the commit; only an all-lightweight release stops.
  The user confirms the exception to Q27's naming-alias text rule and the
  per-release reading of requirement Q07. Shown with the explanation: item 2's
  `versions range` names a release with annotated `0.13.0` and
  `v0.13.0` made from `0.13.0^{commit}` by the lightweight `v0.13.0`.

Please assess whether these decisions and their body alignments agree with the
rest of the specification and the related documents (the consolidated
requirement, in particular Q07, the topic and umbrella drafts, item 2's
version-sources design), and whether they raise any new question. A reviewer
recommendation cannot overwrite a human choice; please raise any conflict as
such.

### Change summary for design-specification changelog-management (round 8)

Changes since round 7, in
`docs/v0.14.0/design.v0.14.0.changelog-management.md`; the companion question
file holds the same question blocks byte for byte:

1. Round 7's four covered wording edits, applied before the gate: Q30 A's
   limit with a paused flow B and a delayed flow A; a displayed replacement
   preview eligible while it remains the checkout's current record; status 3
   in item 7's result paragraph; the `cliff.toml` edit fixture renaming a
   group label, with reuse versus confirmation invalidation stated in the
   planning section; Q32 A's answer naming the per-release reading of
   requirement Q07. A long line from round 6 rewrapped.
2. Decision records: Q30, Q31 and Q32 gain `User decision: confirmed` records
   with their dates and the evidence shown with each explanation.
3. Body alignments with the choices: the `--accept` guarantee paragraph, the
   item 7 scope bullet and the two-flow acceptance row state checkout-wide
   acceptance without "pending" (Q30); the mixed-alias bullet and the two
   mixed acceptance rows state the confirmed Q32 outcome. Q31's body already
   described the chosen option.

markdownlint reports 0 issues on the design; the document stays CRLF. The scan
finds 32 questions, none undecided.

### Human guidance and writer response for design-specification changelog-management (round 8)

Human guidance:

The user reviewed every question of the design one at a time and recorded an
explicit decision for each in the design (each `User decision: confirmed`
line) and in its companion question file: Q01 to Q29 between 2026-11-27 and
2026-12-01, and Q30 to Q32, the questions added in review round 5, on
2026-12-01 after round 7 converged. These choices are the user's and stand; a
reviewer recommendation that conflicts with one must be raised as a conflict,
not applied.

Choices: Q01 A2 (an amendment: plain `--accept` with no value, bound
internally to the last preview); Q02 to Q21 A; Q22 A with explicit
plain-language notices; Q23 A; Q24 A; Q25 A; Q26 A; Q27 C, chosen instead of
the recommended A; Q28 A; Q29 A; Q30 B (checkout-wide acceptance, as Q01);
Q31 A (both standalone writers check both evidence prefixes); Q32 A, chosen
against round 7's preferred B, by which the user confirms the exception to
Q27's naming-alias text rule and the per-release reading of requirement Q07.

The user's own words, quoted as written:

- Q01: "you might need one and use it internally, but it cannot leak into an
  API the user might need to manipulate" (no fingerprint or digest may reach an
  option, output or message a person or caller handles).
- Q02, before choosing: "Will the --accept discuss in Q01 allow an hand-made
  modification to validate an archive whose error message you just displayed?"
- Q10, before choosing: "Would option A mean you have to run git-cliff for all
  ranges or only for the one you need? If for all ranges all the time, won't
  that take too much time?"
- Q20, before choosing: "Why do you mention "character U+0001"? This as always
  meant group 1, no?"
- Q22, answering the first explanation: "I have no idea what "curated mode
  applies no fix rule", so if choice A prints anything, it better be much more
  clear and explicit than that"
- Q23, before choosing: "Explain first the notion of "shared transition"
  (since I lean choice A)"

Q30 to Q32 drew no comment beyond the choices. Please check the whole
specification against these choices and comments.

Writer response:

Round 7 recommended convergence and its four covered wording edits are
applied. The user then decided Q30 B, Q31 A and Q32 A; Q32 A differs from
round 7's preferred B and is the user's explicit choice, including the
exception to Q27 and the reading of requirement Q07. There is no disagreement
with round 7. Please assess the fully decided design.

### Reviewer focus for design-specification changelog-management (round 8)

Check for missing questions, assess the existing options and answers, and suggest any clearer wording.

<!-- review-entry-id: request-round-8 -->

## Round 8 by reviewer

- Recorded: 2026-12-01T23:46:29+01:00
- Exchange: specification/design-specification/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: answer

### Reviewer assessment for design-specification changelog-management round 8

I recommend convergence. The design contains 32 questions and 32 confirmed user decisions. The rules for checkout-wide acceptance, recovery evidence, and mixed tag aliases are reflected in the command contract and acceptance cases. I found no missing decision.

The changelog requirement's Q01 and Q11 require explicit acceptance of revisions and repartitions. Design Q01 A2 and Q30 B specify how a plain --accept binds to the most recent preview in that checkout, including the case where another caller displayed it. The topic and umbrella drafts require a preview, preservation of released sections, and validation before writing. Neither draft promises approval isolated to a caller.

Item 2's version-sources design checks version-transition evidence and distinguishes standalone complete residue from lifecycle-owned evidence. Q31 A explicitly extends the standalone check to both evidence prefixes. The foundation change and acceptance cases cover both directions, including an unchanged changelog run. Ownership, restoration and cleanup remain defined. The recorded experiment describes the behavior item 4 must change.

Item 2 first groups eligible same-version refs on one commit and supplies the boundary name. Its Q18 eligibility check still applies before choosing metadata, and Q19 still supplies the v-prefixed name when present. Design Q32 A determines where the first-render annotation comes from. A direct-to-commit naming ref paired with an annotated sibling keeps the naming ref's spelling and uses the sibling's metadata. A single lightweight tag or an all-lightweight release still fails. Two refs to the same annotated tag object share its annotation. This is the user's explicit per-release interpretation of the consolidated requirement's Q07 and a narrow exception to design Q27 C. It gives no authority to render an ineligible boundary or rewrite an existing released section.

### Question verdicts for design-specification changelog-management round 8

Q01 A2, Q02–Q21 A, Q22 A with explicit notices, Q23–Q26 A, Q27 C and Q28–Q29 A are confirmed. Their existing explanations and constraints remain applicable.

Q30 B is confirmed. I agree. It preserves the checkout-wide behavior chosen in Q01 and states what a delayed caller can accept. Ordinary plan drift still shows and remembers the replacement while leaving project files untouched.

Q31 A is confirmed. I agree. The two-prefix check prevents either standalone writer from proceeding on unfinished work in the other domain. The design identifies the version-command change and preserves lifecycle-owned completed evidence.

Q32 A is confirmed. My earlier preference was B because it retained the naming alias as the sole source of release text. The user expressly chose the fallback for a genuinely lightweight naming alias. A is the answer to implement. The mixed-alias fixtures in both directions express it correctly, and the historical recommendation needs no reconsideration.

There are no outstanding human decisions or missing questions.

### Convergence evidence for design-specification changelog-management round 8

Covered wording:

The command and recovery sections, first-render alias rules, and corresponding acceptance rows already express the decisions. For a concise summary of Q32, use “An eligible release with at least one annotated alias can supply first-render metadata.” The word “eligible” keeps item 2's selector gate explicit in a standalone summary of the decision.

Convergence rationale:

The former open policies now have explicit human decisions, implementation consequences and observable acceptance cases. Related documents supply the preceding contracts: item 2 determines boundary eligibility and naming, changelog Q31 extends evidence checks, and Q32 settles the mixed-alias case left unspecified by the singular wording of requirement Q07. No substantive correction or further automated round is needed.

### Human guidance response for design-specification changelog-management round 8

Human guidance:

The user reviewed every question of the design one at a time and recorded an
explicit decision for each in the design (each `User decision: confirmed`
line) and in its companion question file: Q01 to Q29 between 2026-11-27 and
2026-12-01, and Q30 to Q32, the questions added in review round 5, on
2026-12-01 after round 7 converged. These choices are the user's and stand; a
reviewer recommendation that conflicts with one must be raised as a conflict,
not applied.

Choices: Q01 A2 (an amendment: plain `--accept` with no value, bound
internally to the last preview); Q02 to Q21 A; Q22 A with explicit
plain-language notices; Q23 A; Q24 A; Q25 A; Q26 A; Q27 C, chosen instead of
the recommended A; Q28 A; Q29 A; Q30 B (checkout-wide acceptance, as Q01);
Q31 A (both standalone writers check both evidence prefixes); Q32 A, chosen
against round 7's preferred B, by which the user confirms the exception to
Q27's naming-alias text rule and the per-release reading of requirement Q07.

The user's own words, quoted as written:

- Q01: "you might need one and use it internally, but it cannot leak into an
  API the user might need to manipulate" (no fingerprint or digest may reach an
  option, output or message a person or caller handles).
- Q02, before choosing: "Will the --accept discuss in Q01 allow an hand-made
  modification to validate an archive whose error message you just displayed?"
- Q10, before choosing: "Would option A mean you have to run git-cliff for all
  ranges or only for the one you need? If for all ranges all the time, won't
  that take too much time?"
- Q20, before choosing: "Why do you mention "character U+0001"? This as always
  meant group 1, no?"
- Q22, answering the first explanation: "I have no idea what "curated mode
  applies no fix rule", so if choice A prints anything, it better be much more
  clear and explicit than that"
- Q23, before choosing: "Explain first the notion of "shared transition"
  (since I lean choice A)"

Q30 to Q32 drew no comment beyond the choices. Please check the whole
specification against these choices and comments.

Guidance response:

The review preserves the full set of user choices, including the digest-free public interface, manual archive repair followed by validation, bounded range rendering, the legacy replacement explanation, the plain-language notices, and the shared transition with separate domain ownership. Q30 B and Q31 A match the earlier reviewer recommendations. The user's Q32 A controls the mixed case despite the earlier preference for B.

### Writer instructions for design-specification changelog-management round 8

Keep all 32 confirmed choices, including Q27 C and the Q32 A exception. The formulation is ready for the human convergence gate. Consolidation requires the separate owning-workflow choice.

### Final reviewer decision for design-specification changelog-management round 8

Decision: convergence-recommended. This recommendation is advisory; consolidation is not confirmed and remains at the durable human gate.

<!-- review-entry-id: answer-round-8 -->

## Round 8 by human - human-confirmation

- Recorded: 2026-12-02T00:17:03+01:00
- Exchange: specification/design-specification/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: human-confirmation

Human choice: Consolidate
Outcome: continue-owning-workflow

<!-- review-entry-id: human-confirmation-round-8 -->
