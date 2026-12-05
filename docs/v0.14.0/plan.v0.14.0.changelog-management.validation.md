# v0.14.0 changelog-management implementation tracking and validation

No, it is not implemented.

This document tracks the thirteen steps of the
[implementation plan](plan.v0.14.0.changelog-management.md) for item 4 of the
sibling release tooling umbrella. No step is implemented yet: the foundation
extensions, the shared managed-file transition, the changelog package, the
parity recordings, the `changelog` and `fixes` commands (the first word typed
after the engine's launcher, as `changelog` in `release_alias.bat changelog`,
which `uc` types) and their documentation all remain to be written.

> Initial-skeleton note: this first version was written by the `write-plans`
> skill, before any implementation check. It fills `Goal for Step N` and
> `Step N improvement expectations`, opens every `Analysis of Step N
> implementation state` with "Not started. Step N is not implemented because
> ...", and fills every other per-step section with the literal placeholder
> that an implementation check later replaces.
>
> Every test this document refers to belongs to llm-shared's own development
> suite, run while llm-shared is changed; no `uc`, release or consumer build
> runs it. The Perl corpus and parity recorders run by hand, outside pytest.
>
> Markdown lint note: never leave a space immediately inside an inline code span
> (MD038); write a needed space as the token `[space]`, as in `` `[space]${x}` ``.
> The empty placeholder ends in `)_.` so the line is not pure italic text (MD036).

---

## File-based IO cost clarification for v0.14.0 changelog-management (implementation)

All implementation work must respect the IO classification established in
[the plan](plan.v0.14.0.changelog-management.md#file-based-io-cost-clarification-for-v0140-changelog-management).
The key constraints carried forward from the plan are:

- Curated validation and lookup read `version.txt`, the root and each
  existing declared archive once, write nothing, create no artifact home and
  never provision git-cliff.
- A generated run reads each input once per planning pass, finds candidate
  archives with one listing of `docs/` and asks Git for their status in one
  call, only when a candidate exists.
- git-cliff output stays in memory; the only temporary file is the validated
  `cliff.toml` copy in a private directory outside the project, removed after
  each pass.
- Every project write and delete goes through item 1's managed-write
  boundary inside the shared transition, after evidence is written.

---

## Complexity Bound Clarification for v0.14.0 (implementation)

The scaling target for all v0.14.0 changelog-management code paths is:

- **O(1) amortized per line or per section**: one classification per line,
  dictionary lookups by version key, one destination lookup over the declared
  ranges, one render cache lookup per range.
- **O(n) total per phase**: parsing linear in file bytes, assembled-set checks
  linear in sections, each rule one linear substitution per generated
  section.
- **Release history, O((R + 1) x (V + E + T)) (decision Q13)**: R eligible
  releases, V commits HEAD reaches, E parent edges, T tag records; three Git
  calls, then R + 1 `select_range` runs over the in-memory adapter, each at
  most three graph traversals and two record scans, nothing cached across
  runs. It is the single stated exception to the no-pairwise-tags rule.

Every implemented step should be reviewed against this bound in its
Performance check section.

---

## Step 1. Foundation observations, the changelog domain and the confirmation prompt

### Analysis of Step 1 implementation state

Not started. Step 1 is not implemented because no implementation work has
begun: tag records carry no tagger date, `tags.py` has no release history or
version reservation, and `.release.ini` still refuses the changelog sections.

### Goal for Step 1

Add the tagger date and a path status observation to `git.py`, the release
history and the version reservation to `tags.py`, the changelog domain with
its cross-section validation, a fresh read of one configuration domain, the
interactive yes or no confirmation and the `changelog` provisioning caller.

### Step 1 improvement expectations

- The history's ranges and counts equal `select_range` per tag on every
  selector fixture, the chained, merged-parallel and untagged-commit fixtures
  included, in three Git calls (tag listing, commit graph, HEAD; decision
  Q13); `select_range` and `check_release_version` keep their names,
  parameters and behavior.
- The HEAD selection runs first over the same adapter: an untagged HEAD
  merging the parallel tips `v1.0.0` and `v1.1.0` fails with the
  selector's own "several independent eligible releases" message, while each
  tip's own range stays valid.
- Tag records keep the tag object ID next to the peeled commit, and the old
  four-argument `TagRecord(...)` call still constructs one.
- `path_status` classifies clean tracked, staged only, unstaged only, staged
  plus unstaged, untracked and ignored untracked through one parser and one
  call with `--untracked-files=all --ignored=traditional`, whose flags
  override `status.showUntrackedFiles=no`; a candidate under an ignored
  `docs/` is never clean tracked, from either ignored mode's observed bytes.
- The reservation lists every stable tag naming a version with its class,
  reachability and HEAD position.
- Invalid archive declarations fail every engine command with status 2.
- `read_domain` sees a `.release.ini` changed after the first load.
- The confirmation is `confirm(question)` with no interaction flag, defaults
  to no, and is never shown non-interactively; console detection stays in
  `invocation.py` alone.

### What was implemented for Step 1

_(empty — no check has taken place yet.)_.

### New types or classes introduced for Step 1

_(empty — no check has taken place yet.)_.

### Architecture check for Step 1

_(empty — no check has taken place yet.)_.

### Performance check for Step 1

_(empty — no check has taken place yet.)_.

### Unit test coverage check for Step 1

_(empty — no check has taken place yet.)_.

### Feature integrity for Step 1

_(empty — no check has taken place yet.)_.

---

## Step 2. Shared managed-file transition with creation, deletion and both evidence prefixes

### Analysis of Step 2 implementation state

Not started. Step 2 is not implemented because the evidence and restoration
mechanism still lives only in the version domain, can only replace files,
and `versions set` looks only for version evidence.

### Goal for Step 2

Extract the evidence format and the write, verify and restore mechanism into
`managed_evidence.py` and `managed_transition.py`, extended with creation and
deletion, keep the version layer and its public names unchanged, and make
every standalone writer check leftover evidence of both prefixes.

### Step 2 improvement expectations

- Each version manifest stays byte for byte what item 2 writes, checked against
  manifest bytes the pre-extraction encoder wrote, decoded by the new decoder
  and re-encoded by the version encoder; every version test runs unchanged.
- The version wrappers keep `allocate(prepared, now, pid)` with
  `attempts=2` exhaustion and the version-only `find_evidence`.
- Created files are removed and deleted files recreated on restoration; a
  path that cannot be restored gives status 3 with its retained original.
- `versions set` stops on unfinished or unreadable changelog evidence and
  removes completed standalone changelog residue with a notice.

### What was implemented for Step 2

_(empty — no check has taken place yet.)_.

### New types or classes introduced for Step 2

_(empty — no check has taken place yet.)_.

### Architecture check for Step 2

_(empty — no check has taken place yet.)_.

### Performance check for Step 2

_(empty — no check has taken place yet.)_.

### Unit test coverage check for Step 2

_(empty — no check has taken place yet.)_.

### Feature integrity for Step 2

_(empty — no check has taken place yet.)_.

---

## Step 3. Changelog document model

### Analysis of Step 3 implementation state

Not started. Step 3 is not implemented because no module parses a changelog
into lines, fences, headings, preambles and byte spans.

### Goal for Step 3

Ship `changelog/text.py`, `changelog/headings.py` and `changelog/document.py`:
lines keeping their terminators, one line ending per generated set,
CommonMark fences, the generated and curated heading grammars, the root and
archive preambles and the arrangement of sections as byte spans.

### Step 3 improvement expectations

- Every existing span is copied verbatim wherever it lands; only generated
  material takes the canonical layout.
- A span ending without a line ending that must be followed is refused.
- Mixed endings, a differing archive ending and an open fence fail naming
  the line.
- Preamble failures show the expected lines ready to type.

### What was implemented for Step 3

_(empty — no check has taken place yet.)_.

### New types or classes introduced for Step 3

_(empty — no check has taken place yet.)_.

### Architecture check for Step 3

_(empty — no check has taken place yet.)_.

### Performance check for Step 3

_(empty — no check has taken place yet.)_.

### Unit test coverage check for Step 3

_(empty — no check has taken place yet.)_.

### Feature integrity for Step 3

_(empty — no check has taken place yet.)_.

---

## Step 4. Version classification and release agreement

### Analysis of Step 4 implementation state

Not started. Step 4 is not implemented because nothing classifies the
`version.txt` version or checks released sections against the release
history.

### Goal for Step 4

Ship `changelog/classification.py`: the four cases of requirement Q02 for
both modes, the agreement of releases and sections listing every mismatch at
once, the duplicate check and the released-form target safeguard.

### Step 4 improvement expectations

- Cases 2 and 3 refuse a generated refresh with status 2 naming the tag and
  its state; curated validation follows its own column.
- workspace-halo's untagged `0.0.19` to `0.0.1` are named.
- The released-form target heading names both causes and the way out.

### What was implemented for Step 4

_(empty — no check has taken place yet.)_.

### New types or classes introduced for Step 4

_(empty — no check has taken place yet.)_.

### Architecture check for Step 4

_(empty — no check has taken place yet.)_.

### Performance check for Step 4

_(empty — no check has taken place yet.)_.

### Unit test coverage check for Step 4

_(empty — no check has taken place yet.)_.

### Feature integrity for Step 4

_(empty — no check has taken place yet.)_.

---

## Step 5. Fix rules, legacy conversion and the Perl differential corpus

### Analysis of Step 5 implementation state

Not started. Step 5 is not implemented because fix rules still run only
through the Perl template and nothing reads, converts or checks a
declarative rules file.

### Goal for Step 5

Ship `changelog/rules.py` and `changelog/legacy_rules.py` with the TOML
format on bytes, the built-ins, the legacy parser, the Perl subset converter,
the TOML writer and the transition reader, the starter template, and the
recorded Perl differential corpus with its replay test.

### Step 5 improvement expectations

- Invalid escapes, missing groups and refused constructs fail with the rule
  number before any write.
- Converted `\N` references and `=>` lines get behavior-change notices.
- Each equivalence case reproduces the recorded Perl bytes, and the matching
  legacy backreference case checks the two recorded outcomes and the
  conversion notice; source digests are taken with CRLF read as LF and
  agree on both checkouts.
- Synthetic rules with every construct of the 32-rule consumer convert
  (`test_changelog_consumer_constructs_tdd.py`): the `$1` equivalence cases
  give Perl's recorded bytes exactly; the matching `\1` case states both
  sides (Perl `<`, 0x01, `>`; converted `<beta>`) and its notice.
- The private conversion run records only a non-identifying outcome here,
  such as "32 of 32 rules converted; outputs identical"; this row stays
  pending while the run is unavailable.

### What was implemented for Step 5

_(empty — no check has taken place yet.)_.

### New types or classes introduced for Step 5

_(empty — no check has taken place yet.)_.

### Architecture check for Step 5

_(empty — no check has taken place yet.)_.

### Performance check for Step 5

_(empty — no check has taken place yet.)_.

### Unit test coverage check for Step 5

_(empty — no check has taken place yet.)_.

### Feature integrity for Step 5

_(empty — no check has taken place yet.)_.

---

## Step 6. git-cliff configuration, rendering and section composition

### Analysis of Step 6 implementation state

Not started. Step 6 is not implemented because no engine code chooses,
checks or copies a `cliff.toml`, runs git-cliff on a selector range or
composes a section.

### Goal for Step 6

Ship the closed key set beside item 3's manifest, the configuration
selection and check with its private copy, the renderer with one
provisioning per run and its render cache, the section composer and the
default `cliff.toml` with the `build` parser.

### Step 6 improvement expectations

- Refused keys fail with status 2 before any run, naming file, table, key and
  why.
- Every run passes exactly the design's argument vector with commit ids.
- A reused render provisions nothing; unchanged inputs give the same bytes.
- A project `cliff.toml` edited after validation leaves the first child
  reading the captured copy (`test_first_child_reads_captured_copy`).
- One render goes through the real `GitCliffInvocation` over item 3's
  children fake, reading its `ChildOutcome`, timeout and `Policy.ENGINE`
  (`test_render_through_real_invocation`, decision Q07).
- `compose` returns the raw commit-list position; no provenance type exists
  before Step 7, and Step 6 imports and passes at its own commit.

### What was implemented for Step 6

_(empty — no check has taken place yet.)_.

### New types or classes introduced for Step 6

_(empty — no check has taken place yet.)_.

### Architecture check for Step 6

_(empty — no check has taken place yet.)_.

### Performance check for Step 6

_(empty — no check has taken place yet.)_.

### Unit test coverage check for Step 6

_(empty — no check has taken place yet.)_.

### Feature integrity for Step 6

_(empty — no check has taken place yet.)_.

---

## Step 7. Placement, provenance and repartition

### Analysis of Step 7 implementation state

Not started. Step 7 is not implemented because nothing places released
sections, reads a provenance record or classifies candidate archives.

### Goal for Step 7

Ship `changelog/placement.py` and `changelog/provenance.py`: destinations and
gaps, empty declared ranges, repartition detection, the assembled-set checks,
the provenance record and the ownership classification of obsolete archives.

### Step 7 improvement expectations

- The first release in a gap stops the run before any write.
- An obsolete archive is a source only when listed, matching after line
  ending normalization, tracked and clean; a listed archive recreated with
  the recorded bytes at an ignored untracked path stops with status 2 and is
  kept (`test_ignored_recreation_is_kept`), and so is one under an ignored
  `docs/` directory (`test_ignored_parent_directory_is_kept`).
- `baseline_of` builds the provenance baseline from Step 6's raw position.
- A plan differing by more than the rebuilt target is a pending
  repartition.

### What was implemented for Step 7

_(empty — no check has taken place yet.)_.

### New types or classes introduced for Step 7

_(empty — no check has taken place yet.)_.

### Architecture check for Step 7

_(empty — no check has taken place yet.)_.

### Performance check for Step 7

_(empty — no check has taken place yet.)_.

### Unit test coverage check for Step 7

_(empty — no check has taken place yet.)_.

### Feature integrity for Step 7

_(empty — no check has taken place yet.)_.

---

## Step 8. First render of missing history and explicit revision

### Analysis of Step 8 implementation state

Not started. Step 8 is not implemented because a missing root cannot be
rebuilt from tags and a released section cannot be revised.

### Goal for Step 8

Ship `changelog/first_render.py` and `changelog/revision.py`: release
metadata from tag aliases, terminal metadata trimming, the commit list
located from its baseline, candidates for a changed or baseline-free
section, the `--commit-list-lines` region and the new baseline.

### Step 8 improvement expectations

- llm-shared's `v0.14.0` first render gives its whole subject as title.
- An all-lightweight release stops the run; mixed releases follow design Q32.
- When the alias notice shows a tag date, it is a readable local time with
  its offset in the zone passed to it, each value labelled with the alias that
  supplied it, while the heading keeps the source tag's calendar day
  (decision Q11, `test_notice_dates_are_local_and_labelled`, with a fixed
  `-05:00` zone and an instant near midnight); a notice that shows no date
  gains none, a lightweight ref gets no invented timestamp, and two refs to one
  tag object give no notice.
- A revision replaces only the recorded region while the section digest
  matches, and otherwise fails with suggested ranges.

### What was implemented for Step 8

_(empty — no check has taken place yet.)_.

### New types or classes introduced for Step 8

_(empty — no check has taken place yet.)_.

### Architecture check for Step 8

_(empty — no check has taken place yet.)_.

### Performance check for Step 8

_(empty — no check has taken place yet.)_.

### Unit test coverage check for Step 8

_(empty — no check has taken place yet.)_.

### Feature integrity for Step 8

_(empty — no check has taken place yet.)_.

---

## Step 9. Curated validation, links and lookup

### Analysis of Step 9 implementation state

Not started. Step 9 is not implemented because a hand-written changelog has
no validation and no lookup.

### Goal for Step 9

Ship `changelog/curated.py`: the six checks in the design's order collecting
every failure, the working-link parser and resolver, the LF lookup and the
read-only release validation.

### Step 9 improvement expectations

- Curated mode reads only `version.txt`, the root and existing declared
  archives, and never creates the artifact home, locks or provisions.
- workspace-halo fails naming its untagged versions, every file intact.
- Links inside code, unused definitions and absolute destinations do not
  count.

### What was implemented for Step 9

_(empty — no check has taken place yet.)_.

### New types or classes introduced for Step 9

_(empty — no check has taken place yet.)_.

### Architecture check for Step 9

_(empty — no check has taken place yet.)_.

### Performance check for Step 9

_(empty — no check has taken place yet.)_.

### Unit test coverage check for Step 9

_(empty — no check has taken place yet.)_.

### Feature integrity for Step 9

_(empty — no check has taken place yet.)_.

---

## Step 10. Changelog plan, preview text and the preview record format

### Analysis of Step 10 implementation state

Not started. Step 10 is not implemented because the changelog pieces are not
assembled into one plan with its digest and its preview, and no request type
states what a run asks for.

### Goal for Step 10

Ship `changelog/planning.py` and `changelog/preview_record.py` with no lock
and no write: the planning request `ChangelogRequest`, one fresh read of every
input, the plan and its digest listing, the preview text, and the encoding and
decoding of the private preview record.

### Step 10 improvement expectations

- Two runs on unchanged inputs give the same plan and digest; the preview
  holds no digest.
- A real `ChangelogRequest` planned with the fake starter gives the complete
  preview bytes and an encoded record of its digest, with no `transition`
  module imported (`test_real_request_gives_preview_bytes`), so the step
  passes with Step 11 absent.
- Planning takes no lock and writes no file.

### What was implemented for Step 10

_(empty — no check has taken place yet.)_.

### New types or classes introduced for Step 10

_(empty — no check has taken place yet.)_.

### Architecture check for Step 10

_(empty — no check has taken place yet.)_.

### Performance check for Step 10

_(empty — no check has taken place yet.)_.

### Unit test coverage check for Step 10

_(empty — no check has taken place yet.)_.

### Feature integrity for Step 10

_(empty — no check has taken place yet.)_.

---

## Step 11. Confirmed changelog transition and item 5's entry points

### Analysis of Step 11 implementation state

Not started. Step 11 is not implemented because Step 10's plan is not
confirmed, locked, replanned or written, its preview record is not kept, and
item 5 has no entry point.

### Goal for Step 11

Ship `changelog/transition.py` and the lock-protected reading, writing and
removal of the preview record: the brief lock reconciliation, the prompt
before the lock, the locked replan reusing unchanged renders, the ordered
writes through the shared transition and item 5's four entry points.

### Step 11 improvement expectations

- A run ending before its transition writes no project file; only a
  non-interactive preview writes its private record, under the lock.
- `--accept` writes only a replan equal to the remembered preview.
- An ordinary refresh renders once; an empty plan under another lock is
  status 1.
- Item 5's apply never acquires or releases a supplied lock and keeps its
  evidence.
- A `cliff.toml` group renamed between the passes stops a confirmed plan with
  status 1, the new preview and no write
  (`test_renamed_group_between_passes_stops`); a comment-only edit renders
  again and keeps the confirmation
  (`test_comment_edit_between_passes_keeps_confirmation`).
- Redirected stdin without `--non-interactive` never calls `confirm`.

### What was implemented for Step 11

_(empty — no check has taken place yet.)_.

### New types or classes introduced for Step 11

_(empty — no check has taken place yet.)_.

### Architecture check for Step 11

_(empty — no check has taken place yet.)_.

### Performance check for Step 11

_(empty — no check has taken place yet.)_.

### Unit test coverage check for Step 11

_(empty — no check has taken place yet.)_.

### Feature integrity for Step 11

_(empty — no check has taken place yet.)_.

---

## Step 12. Parity recordings and the membership check

### Analysis of Step 12 implementation state

Not started. Step 12 is not implemented because no recording compares the
engine with the legacy pipeline or proves git-cliff's commit membership
under the engine's arguments.

### Goal for Step 12

Ship the by-hand parity recorder, its committed recordings and the replay
tests: root-only output equal to the recorded legacy output apart from the
listed differences, and rendered commits equal to `git rev-list` of the
selector's range for the default and each ordering key.

### Step 12 improvement expectations

- Recordings carry file digests, the recording date, LF-normalized source
  digests, the frozen commit and every input tag ref with its object ID; a
  stale digest or a missing ref list fails the replay.
- Membership compares rendered and `rev-list` identities with a count
  per commit, not as sets, and checks order separately; a duplicated rendered entry fails
  (`test_duplicated_entry_fails`).
- Every observed difference is listed here with its reason before it is
  accepted.

### What was implemented for Step 12

_(empty — no check has taken place yet.)_.

### New types or classes introduced for Step 12

_(empty — no check has taken place yet.)_.

### Architecture check for Step 12

_(empty — no check has taken place yet.)_.

### Performance check for Step 12

_(empty — no check has taken place yet.)_.

### Unit test coverage check for Step 12

_(empty — no check has taken place yet.)_.

### Feature integrity for Step 12

_(empty — no check has taken place yet.)_.

---

## Step 13. Commands, aliases, integrated acceptance and documentation

### Analysis of Step 13 implementation state

Not started. Step 13 is not implemented because `changelog` and `fixes` are
not shipped operations, the two options do not parse, and no alias fragment
or reference page exists.

### Goal for Step 13

Ship the `changelog` and `fixes` handlers (their entries in `cli.py`'s
`SHIPPED_HANDLERS`, which make the two commands reachable) with `--accept` and
`--commit-list-lines`, the output contract and statuses, the curated
plain-language notices, `bin/changelog.doskey`, the acceptance matrix end to
end and the reference documentation.

### Step 13 improvement expectations

- Every design acceptance row passes through `cli.main`, the ordering-key
  and frozen-inputs rows included (`test_ordering_keys_keep_commits`,
  `test_frozen_inputs_root_only`, decision Q08), replaying Step 12's
  recorded outputs.
- Every other handler rejects the two new options.
- Every failure states what stopped, where, why and what to type.
- Coverage of the new and changed production modules is 100%.

### What was implemented for Step 13

_(empty — no check has taken place yet.)_.

### New types or classes introduced for Step 13

_(empty — no check has taken place yet.)_.

### Architecture check for Step 13

_(empty — no check has taken place yet.)_.

### Performance check for Step 13

_(empty — no check has taken place yet.)_.

### Unit test coverage check for Step 13

_(empty — no check has taken place yet.)_.

### Feature integrity for Step 13

_(empty — no check has taken place yet.)_.
