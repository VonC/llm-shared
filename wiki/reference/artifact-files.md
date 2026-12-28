# Artifact files and naming conventions

<img src="../assets/logo-llm-shared-documents-transparent.png" alt="" width="200" align="right">

<!-- markdownlint-disable MD013 -->

📝 Every file the workflow reads or writes, split between the versioned
documents under `docs\`, the six `a.*` files kept at the project root, and
every other transient `a.*` file, which lives in the review artifact home.

## Invocation model

Workflow skills create and consume most of these files automatically. Humans
normally inspect them at validation gates and edit only the artifacts whose
workflow explicitly requests an answer or approval. Use this reference when a
manual tool invocation needs an exact path or naming contract.

## 📚 Versioned documents under docs

A single-topic effort normally keeps one version slug `vX.Y.Z` and one topic
slug through every phase. A collection can keep one umbrella draft while its
independently developed requirements use their own item slugs:

`/process-draft` chooses one effort directory and keeps every versioned
document for that effort there:

| Layout | Effort directory for `vX.Y.Z` |
| --- | --- |
| Flat | `docs/` |
| Minor version | `docs/vX.Y/` |
| Full version | `docs/vX.Y.Z/` |
| Minor and full version | `docs/vX.Y/vX.Y.Z/` |
| Full version and slug | `docs/vX.Y.Z/<slug>/` |

The full-version layout is the recommended default. In the patterns below,
`<effort-dir>` means whichever one of these five layouts contains the
canonical draft.

| Pattern | Written by | Holds |
| --- | --- | --- |
| `docs\draft.<topic>.md` | the author | the raw idea, no version yet |
| `<effort-dir>/draft.vX.Y.Z.<slug>.md` | `/process-draft`, then `/split-and-define` for collections | the classified, branched draft; an umbrella carries the ordered status index, while an umbrella continuation writes the focused child into its item branch |
| `<effort-dir>/feature-request.vX.Y.Z.<topic>.md` | `/write-requirement` | new behavior to build |
| `<effort-dir>/issue.vX.Y.Z.<topic>.md` | `/write-requirement` | a bug or missing behavior |
| `<effort-dir>/design.vX.Y.Z.<topic>.md` | `/write-design` | scope, constraints, acceptance cases |
| `<effort-dir>/plan.vX.Y.Z.<topic>.md` | `/write-plans` | numbered implementation steps |
| `<effort-dir>/plan.vX.Y.Z.<topic>.validation.md` | `/write-plans`, then `/implementation-check` | per-step verdicts and checks |
| `<effort-dir>/review.<type>.vX.Y.Z.<topic>.md` | the review exchange | append-only specification or code review evidence |

### Effort-directory recognition

For `docs/vX.Y.Z/<slug>/`, the folder slug must match
`[a-z0-9][a-z0-9_-]*`. At least one immediate regular file must have a supported
kind and the exact enclosing version and slug, treating `-` and `_` as
equivalent. Qualifying kinds are `draft`, `feature-request`, `issue`, `design`,
ordinary `plan`, and `validation-plan`; the last uses
`plan.vX.Y.Z.<slug>.validation.md`. A draft is optional for recognition.

| Contents of `docs/v1.2.3/my-effort/` | Directory recognized? |
| --- | --- |
| `issue.v1.2.3.my_effort.md` | Yes, matching requirement alone suffices. |
| `plan.v1.2.3.my-effort.validation.md` | Yes, `.validation` identifies the document kind. |
| No files, images, scratch files, or review transcripts only | No. |
| `issue.v1.2.4.my-effort.md` or `issue.v1.2.3.other.md` only | No, version or slug differs. |
| `issue.v1.2.3.my-effort-extra.md` only | No, a subtopic does not establish the parent effort identity. |
| `nested/issue.v1.2.3.my-effort.md` only | No, evidence must be immediate. |

Names such as `images` and `sub` are allowed when their matching effort file
exists. Uppercase or dotted slug directories and the deeper
`docs/vX.Y/vX.Y.Z/<slug>/` shape are unsupported. The four older layouts remain
recognized when empty. Both directory discovery routes recheck current
filenames and file types without reading bodies or caching eligibility;
filesystem errors propagate.

See [why effort folders need document evidence](../explanation/why-effort-folders-need-document-evidence.md)
for the rationale and [the shared layout rule](../../rules/docs_layout.md)
for the writing and discovery contract.

### Document selector contract

Utilities do not need the effort directory when they already know the full
version, slug, and document type. The selector checks recognized directories
across all five supported layouts for that version. For example:

```text
pw document v10.0.0 route-cleanup plan
```

prints the unique repository-relative plan path. Supported types are `draft`,
`requirement`, `feature-request`, `issue`, `design`, `plan`, and
`validation-plan`. `requirement` accepts either concrete requirement prefix.
Hyphens and underscores in the slug compare as equivalent.

The match is exact: asking for `route-cleanup` does not silently select
`route-cleanup-extra`. No match returns the not-applicable exit code. If the
same selector exists in more than one supported layout, resolution fails as
ambiguous instead of choosing the newest or first copy.

Workflow selection uses the canonical draft's parent first, then requires a
unique fallback when a requested role is missing there. That separate contract
is specified under [workflow document selection](pw-launcher.md#workflow-document-selection).

### Direct and umbrella draft relationships

For an umbrella continuation, the focused child at
`<effort-dir>/draft.vX.Y.Z.<item-slug>.md` is a required on-disk artifact in the
item branch. `/process-draft` reads it back after branch creation and does not
open the approval gate until the file exists. That file is authoritative for
human review and later revisions; a copy rendered in conversation is only a
preview.

For a single topic, the draft and requirement usually share a slug:

```txt
docs\v10.0.0\draft.v10.0.0.route-cleanup.md
docs\v10.0.0\issue.v10.0.0.route-cleanup.md
```

For a collection, the umbrella draft deliberately keeps the collection slug:

```txt
docs\v10.0.0\draft.v10.0.0.sentinel.md
docs\v10.0.0\issue.v10.0.0.route-cleanup.md
branch: route_cleanup
```

The umbrella is marked explicitly:

```md
- Type: collection (feature-requests and issues)
- Draft role: umbrella
```

Its exact `## List of feature-requests and issues to create` section starts
with this compact schema:

```md
| Order | Type | Key title | Slug | Status | Requirement | Validation plan |
| --- | --- | --- | --- | --- | --- | --- |
```

`Order` is consecutive from 1. `Status` is `pending` or `completed`. Pending
rows use `-` for both paths; completed rows name an existing requirement and a
validation plan whose document-level status is `Yes, it is implemented.`.
`implementation-check` owns the completed transition.

The requirement filename, not the umbrella draft filename, identifies the
current item. The shared menu-less resolver used by `pw skill` and `pw handoff`
accepts this layout only when the normalized branch leaf matches exactly one
requirement and that requirement has exactly one related direct or canonical
umbrella draft. Same-version proximity alone is not a relationship.

## 🤖 Configured independent-review runtime files

The versioned project-root `.review-artifacts.ini` optionally selects one
repository-relative artifact home. When the declaration is absent, the home is
`.reviews`. The home itself is ignored through its exact catch-all `.gitignore`;
protocol results return paths below that home, and callers must not reconstruct
them.

| File | Role |
| --- | --- |
| `a.review-*` | current request, answer, coordination, tombstone, lock, migration journal, or archived recovery evidence |
| `a.code-review-evidence.<version>.<slug>.step-<step>.json` | retained code-review evidence manifest, retired after answer publication |
| returned `paths.scope` | core-owned resolved test-scope capture bound to the current code-review round; archived or removed with the exchange |

The versioned `review.<type>.<version>.<slug>.md` transcript is the exception:
it stays beside the reviewed document rather than in the runtime home. See the
[independent review contract](independent-review-mode-contract.md#artifact-home-configuration-and-migration)
for declaration, migration, and exact naming rules.

## 📌 The six a-dot files kept at the project root

[`rules/artifact_files.md`](../../rules/artifact_files.md) keeps only these at
the root: each is a human-facing handoff point or a configuration read there
on purpose. The root `a.*` gitignore line keeps them out of Git.

| File | Role |
| --- | --- |
| `a.ghog.log` | redirect target of every LLM-driven groundhog run; overwritten per run, never deleted |
| `a.ghog.status` | groundhog run lifecycle line: `state=running pid=...`, then `state=done exit=...` |
| `a.commit` | grouped-commit plan, one block per group, replayed by `gcba` |
| `a.prompt.txt` | next-step prompt written by `pw` and `pw handoff` |
| `a.prompt_memory` | per-branch workflow state: branch, locked topic, current step |
| `a.sensitive.replacements.local.txt` | project rules read by the sensitive commit hooks |

Any other root file needs the human's confirmation first.

## 🧾 Working a-dot files in the artifact home

Every other `a.*` file lives in the review artifact home described above,
never at the root. Tools resolve it through `tools/artifact_home.py` (Python)
or `bin\artifact_home.bat` (batch); both create the home with its `*` ignore
file and move a legacy root copy of the same name into it once.

| File | Role |
| --- | --- |
| `a.diff` | snapshot of the staged diff written by `gcmp` and the `gdca` alias, justifies the grouping |
| `a.docs` | dump of the merged branch documents for the merge reword |
| `a.md` | scratch analysis: release-prep notes, or activity-report elements |
| `a.<base>.open.questions.md` | companion file of a review round, managed by `oqm.bat` |
| `a.prepare-release.active` | flag telling a callee skill to hand control back to `/prepare-release` |
| `a.activity-report.<start>-<end>.md` | the activity report (plus `.html` and `.pdf`) |
| `a.profile.html` | pyinstrument profile of one slow test |
| `a.radon_cc_report.txt` | cyclomatic-complexity report written by `check.bat` |
| `a.prj.path.sum`, `a.prj.path.sum.in` | venv path fingerprint used by `prj_path_sum.bat` |
| `a.oqm.senv.log` | parked senv preamble of one `oqm.bat` call |
| `a.sensitive.*.local.*`, `a.credential-verify.local.json`, `a.mailmap.local.txt` | sensitive-history scan outputs and drafts (the rules file stays at the root) |
| `a.<slug>.step<x>.journal.md`, `a.<slug>.step<x>.handoff.md` | the code writer's private step notes, see `instructions/step-journal.md` |
| `a.<slug>.step<x>.tmp.*`, `a.<slug>.tmp.*` | step and effort scratch, deleted by `prepare-release` |
| `a.tmp.*` | scratch of no effort, deleted by hand |

## Session checkpoints and usage receipts

| File in the artifact home | Contract |
| --- | --- |
| `a.session-resume.local.md` | One latest comprehensive resume prompt per checkout, independent of branch and topic; its first line starts with the pausing agent id, as in `# claude: Resume session: ...`; replaced only after a new pause snapshot is complete |
| `a.session-resume.used.local.md` | Usage receipt identifying the prompt basename, exact-byte SHA-256, absolute checkout, timestamp with offset, whether `--force` was used, the pausing and resuming agent ids, and any user-approved agent override |

These are retained private artifacts, never staged or committed, and are not
`tmp` scratch removed by release preparation. Existing journals and handoffs
retain the longer history. A successful pause publishes the complete prompt
before clearing the old receipt. The exact filename selects the checkpoint;
neither modification times nor older unused handoffs are used for selection.

`status-session` samples the same exact prompt and receipt without modifying
them. A complete prompt with no receipt, or a valid receipt for the same basename
and checkout but a different SHA-256, is unprocessed. A matching receipt means
already used, not task completed. Missing prompts and already-used prompts both
produce an explicit no-unprocessed-prompt status and a three-point summary from
the latest notes, handoffs and journals. Unprocessed prompts instead supply the
three-point summary themselves. Each response names relative source paths.

Status reports malformed or unreadable state as undetermined, with the diagnostic;
it never treats a failed check as absence. It honors the configured artifact home
using read-only validation, creates nothing if the home is missing, and neither
updates the receipt nor executes recorded actions. Its
[template](../../templates/status-session.template.md) produces a response only.

| State sampled when `resume-session` is invoked | Behavior |
| --- | --- |
| Complete prompt, no receipt | Read, reconcile, record use, continue |
| Valid receipt matches the prompt, checkout, and SHA-256 | Resume from the latest notes, with the used prompt as background; `--force` rereads the prompt instead |
| Valid receipt for this prompt path and checkout has a different SHA-256 | Treat as a new prompt, then read and reconcile |
| Missing prompt | Resume from the latest notes, as after a reboot without a pause; write no receipt |
| Empty, unreadable, or incomplete prompt | Report the problem and stop without changing the receipt |
| Malformed or unreadable receipt, wrong prompt basename or checkout | Report the problem and stop, including with `--force` |

Before reconciling, the agent compares the prompt's agent id (`claude`,
`chatgpt`, `gemini`, `copilot`, `grok` or another host name) with its own.
A different or missing id stops the turn with a notice asking the user to
consent to resuming here; `--force` does not skip that question. A pause asks
the same question before replacing an unresumed prompt from another agent.

Before recording use, the agent verifies required references, reconciles the
checkout and live jobs, and samples the prompt digest and receipt again.
A blocking discrepancy or receipt-write failure stops task execution. The
receipt means the context was recovered; it neither proves completion nor locks
the checkout against another agent. `--force` changes only reuse eligibility.

Outside every checkout, one private session journal per user indexes these
checkpoints: `%USERPROFILE%\.llm-shared\sessions.journal.md`, or
`$HOME/.llm-shared/sessions.journal.md` where `USERPROFILE` is unset. Its
folder holds a `.gitignore` containing `*`. Each pause appends an entry with
the agent id, branch, HEAD, prompt SHA-256 and a short summary; each resume
appends one with its source (prompt or notes), agent and override outcome.
Per checkout, a new entry replaces the older entry of the same kind, so at most
one pause and one resume entry remain. `list-session` reads it without
changing it, checking each waiting prompt's SHA-256 on disk. The journal is an
index: the prompt and receipt still decide what `resume-session` does. Agents
write it only through `bin\session_journal.bat`, a plan then a separate apply
that keeps a backup; see the
[session journal command](session-journal-command.md).

The root `a.prompt.txt` belongs to `pw` routing and is not a session checkpoint.
See [session templates](templates.md#session-continuity-templates) and
[pause/resume usage](../how-to/pause-and-resume-a-session.md).

## 🧪 Groundhog files

| File | Where | Role |
| --- | --- | --- |
| `.testmondata` | root | the testmon database; deleted and rebuilt by a whole-suite sequential `ghog full`, preserved by grouped and parallel full runs |
| `a.ghog.log` | root | redirect target of every LLM-driven run; overwritten per run, never deleted |
| `a.ghog.status` | root | run lifecycle line: `state=running pid=...`, then `state=done exit=...` |
| `a.ghog.failures` | artifact home | failing node ids of the last full run, the focus baseline |
| `a.ghog.day.ok` | artifact home | whole-suite proof marker: scope, fingerprint, timing, digest, and proof level |
| `a.ghog.day.<group>.ok` | artifact home | isolated proof marker for the named group; never whole-suite proof |
| `a.ghog.outliers` | artifact home | duration-outlier floor and accepted exclusions |
| `a.test-lifecycle-cpu.local.json` | artifact home | per-checkout lifecycle CPU proofs and accepted slow-test exceptions; see [test lifecycle limits](test-lifecycle-limits.md) |
| `a.ghog.senv.log`, `a.ghog.senv.txt` | artifact home | parked senv preamble of one call, replayed and deleted by the tool |

The project-root `.ghog-groups` declares test/source membership patterns.
Requirement metadata selects the effort's scope. See
[levels, groups, and saved proof](ghog-commands-and-exit-codes.md) for matching
rules and proof invalidation.

## 🚀 Version and release files

| File | Role |
| --- | --- |
| `version.txt` | first line `X.Y.Z-SNAPSHOT -- <title>`, then the release-notes summary |
| `CHANGELOG.md` | one section per release, folded in by `update-changelog.bat` |

The release engine keeps its own files in the project's artifact home:

| Name | Role |
| --- | --- |
| `a.release-transaction.<id>/` | the record of one release or snapshot, `record.json`, and the message of its tag |
| `a.release-handoff.<id>.bat` | the variables `pre` gives to one build |
| `a.version-transition.*/`, `a.changelog-transition.*/` | copies of the files before a write, with a `manifest.json` naming their owner |
| `a.release-cleanup.<handle>.json`, `a.release-cleanup.handles.json` | a listing that waits for its acceptance, and the handles already used |
| `a.release-archive/` | files of a release a person settled by hand; the engine never reads them |

Use `cleanup` to delete what a release or a snapshot left, not your own hand: it
can still be pending. See
[Engine files and their cleanup](build-release-lifecycle.md#engine-files-and-their-cleanup).
A copy directory no release owns follows
[Version sources](version-sources.md#recovery-evidence).

Related: [Independent review mode contract](independent-review-mode-contract.md),
[Document templates](templates.md),
[ghog commands and exit codes](ghog-commands-and-exit-codes.md).
