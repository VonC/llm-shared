# llm-shared wiki

<!-- markdownlint-disable MD013 -->

<img src="assets/logo-llm-shared-transparent.png" alt="llm-shared logo: a chat window containing the four llm-shared themes" width="200">

## The main purpose: AI-assisted development with review and reset loops

llm-shared is first a structured development workflow assisted by AI, from a
rough idea to a tagged release. It turns natural-language intent into a
requirement, design, implementation plan, code, validation evidence, grouped
commits, and release artifacts. Each phase leaves a durable file that the next
human or model can inspect.

Its defining feature goes beyond the usual "spec-driven workflow": **the AI
must review what it has just generated, and a human validates the resulting
decisions**.

- After generating a requirement, design, or plan, the AI challenges it with
  a fixed question template: options, pros and cons, a recommended answer with
  rationale, and a place for the human answer. The decisions are consolidated
  and reviewed again until no material question remains. Each writer identifies
  the artifact it just created explicitly, so a phrase that resembles an old
  decision cannot make the workflow mistake writing for completed review.
- After generating code, the AI checks that implementation against the exact
  requirement, design, and numbered plan step. It also applies the project's
  standing directives for architecture, performance, line budget, security,
  observability, tests, and any additional quality criteria the team defines.
  Missing work produces an explicit `No` verdict, is implemented, and is
  checked again. A human reviews the evidence before the workflow advances.
- Before handing implementation to its check, the AI drives the
  [groundhog reset loop](explanation/groundhog-as-a-reset-loop.md):
  linters and structural checks, affected tests, then the complete test suite
  with a fresh coverage measurement. The objective is the project coverage
  gate—100% by default—and a duration gate stops an otherwise-green run when a
  test call is both a statistical outlier and above the configured time floor.
  The AI fixes failures, coverage gaps, and actionable slow tests, then starts
  the day again until the objective is green or a safety stop needs human
  judgment. Follow [your first groundhog walk](tutorials/03-your-first-groundhog-walk.md)
  to see the three stations in action.
- Every completed implementation step ends at the grouped-commit gate. The AI
  reconstructs coherent, least-dependent-first commits and writes informative
  multi-line Conventional Commit messages: a comprehensive `Why:` section for
  intent and resulting state, and a `What:` section for the concrete changes.
  The human validates the groups before replay. See
  [why grouped commits carry that history](explanation/why-grouped-commits.md)
  and [how to review and replay them](how-to/group-commits-into-conventional-messages.md).
- The release phase is equally complete: AI-assisted scope detection from
  `main`, a feature, or `develop`; conflict preview; safe replay or `--no-ff`
  merge selection; and structured merge rewording. A feature in an umbrella
  stops on integration with the next ordered requirement while any row is
  pending. An exhausted umbrella continues with release notes, versions,
  changelog, and a final preparation
  commit. The workflow requires a clean tree and pushes the committed branch
  to every configured `origin` destination before each next-step handoff;
  a failed push blocks it. The human approves the topology and later runs the
  final build/tag action. Start with
  [why release branch roles matter](explanation/why-release-branch-roles-matter.md)
  or [prepare a release from any branch](how-to/prepare-a-release.md).

The human decision points are collected in
[Where the human stays in the loop](explanation/where-the-human-stays-in-the-loop.md):
draft setup and child approval, document questions and consolidation, commit
replay, optional independent-review convergence, and release choices. Between
those points the agent owns the next skill and its supporting commands. A
settled plan proceeds to implementation unless the human requests `stop here`.

At any phase, `pause-session` saves a comprehensive private prompt in the
checkout's review artifact home and stops task work. `resume-session` reads it,
reconciles current state, records use, and continues authorized work. A usage
receipt prevents accidental rereading of that exact prompt; `--force` permits
an explicit reread while preserving pending approvals. `status-session` reports
whether an unprocessed prompt exists and gives three summary points from it or
the latest notes, handoffs and journals, without resuming work. `list-session`
lists, from a private journal in `%USERPROFILE%\.llm-shared`, every folder with
a session waiting to be resumed and the agent that should resume it. Without
an unprocessed prompt, as after a reboot, `resume-session` resumes from the
latest notes. Start with
[Pause and resume a working session](how-to/pause-and-resume-a-session.md), or
consult the [template](reference/templates.md#session-continuity-templates) and
[artifact](reference/artifact-files.md#session-checkpoints-and-usage-receipts)
references.

This makes self-review part of the workflow topology, not optional prompting
advice. The first generated answer is a draft; the reviewed, human-validated
artifact is the input to the next phase. This is the central idea presented in
[slide 4 of the project deck](../docs/llm-shared_presentation.html#solution-workflow-phases)
and developed further in [Why the LLM reviews its own work](explanation/why-the-llm-reviews-its-own-work.md).

An opt-in **independent review mode** adds a separate requestor, reviewer, and
human gate around settled specification and implementation work. Start with
[why independent review mode separates authority](explanation/independent-review-mode-and-human-authority.md)
to see how it differs from the self-review loop. Its main goal is the automatic
exchange between those two agent sessions: the requestor actively waits after a
request, the reviewer actively waits after a change-request answer, and each
replacement round wakes the counterpart without another user instruction.
Neither role may create or contact the other; the human or an external reviewer
service starts each role independently. Convergence still stops at the human
gate. The reviewer continues in the quiet `wait-any-request` for another
request under the configured artifact home. Codex keeps an attached active
turn; Claude uses background completion with automatic resumption. Enter
`resume` to recover a
session through migration, role selection, and automatic ownership pickup.

## Four officially supported AI environments

One shared Markdown instruction body is exposed through the native discovery
mechanism of four supported environments:

- Anthropic Claude Code;
- OpenAI ChatGPT Codex;
- Google Gemini Antigravity;
- GitHub Copilot.

The wrappers differ, but the workflow, templates, review gates, and artifacts
do not. Grok has portable redirects for every shared command and one-shot prompt
under `.grok/commands/`, loaded explicitly; native discovery is unverified.
Any other agent that can read and write workspace files can also be handed the
same instruction bodies. Plain chat without filesystem tools cannot complete
local pause/resume verification. See [One body, many agents](explanation/one-body-many-agents.md).
That explanation covers how instructions, templates, supporting files, and
tools form a skill, and how host-specific scaffolding redirects to it. The
[compatibility reference](reference/repository-layout.md#llm-compatibility)
lists current entry points; the
[adapter guide](how-to/add-an-llm-adapter.md) covers adding your preferred host.

## Additional utilities are first-class too

The repository also ships independent tools and skills that remain useful
outside the complete document-to-release chain: the groundhog test-reset loop,
conventional commit grouping, selective release preparation, release notes,
Git-history dashboards, sensitive-history scanning and sanitization, activity
reports, presentation generation, local wiki serving, and deterministic Git
history diagrams. These are additional goodies, not hidden implementation
details; each has its own task-oriented documentation below.

Each page carries the logo and emoji of its main theme: 📝 the document
pipeline, 🔁 self-review and handoff, 🧪 the groundhog test gate, 📊 the shared
trail, or 🤖 llm-shared as a whole. The logo sources are documented in
[assets/logo-prompts.md](assets/logo-prompts.md).

The wiki follows [Diátaxis](https://diataxis.fr/) and always presents its four
purposes in this order: explanation, tutorials, how-to guides, then reference.

## 💡 Explanation

Background and reasoning: understand why the workflow and utilities make
their choices.

### AI-assisted development workflow explained

- 🤖 [Why independent review mode separates authority](explanation/independent-review-mode-and-human-authority.md)
- 📝 [Why documents come before code](explanation/why-documents-before-code.md)
- 📝 [Why effort folders need document evidence](explanation/why-effort-folders-need-document-evidence.md), including [what changed since Ruben's original PR](explanation/why-effort-folders-need-document-evidence.md#what-changed-since-rubens-original-pr)
- 🔁 [Why the LLM reviews its own work](explanation/why-the-llm-reviews-its-own-work.md)
- 🔁 [Where the human stays in the loop](explanation/where-the-human-stays-in-the-loop.md)
- 🔁 [One launcher, three modes](explanation/one-launcher-three-modes.md)
- 🤖 [One body, many agents](explanation/one-body-many-agents.md)

### Additional utilities explained

- 🤖 [Why project logos use a shared visual system](explanation/why-project-logos-use-a-shared-visual-system.md)
- 🧪 [Groundhog as a reset loop](explanation/groundhog-as-a-reset-loop.md)
- 🧪 [Why fast tests keep the work they assert](explanation/why-fast-tests-keep-the-work-they-assert.md)
- 📊 [Why grouped commits, least dependent first](explanation/why-grouped-commits.md)
- 📊 [Why the spell check mirrors VS Code](explanation/why-the-spell-check-mirrors-vs-code.md)
- 📊 [Why release branch roles matter](explanation/why-release-branch-roles-matter.md)
- 📊 [Why Git history diagrams use explicit arrows](explanation/why-git-history-diagrams-use-explicit-arrows.md)
- 📊 [Why sensitive-history replacement needs context](explanation/why-sensitive-history-needs-context.md)
- 📊 [Why sensitive commit protection uses two hooks](explanation/why-sensitive-commit-protection-uses-two-hooks.md)
- 🤖 [Why a trimmed export keeps three regions](explanation/why-a-trimmed-export-keeps-three-regions.md)

## 🎓 Tutorials

Learning by doing: follow the steps in order and inspect the result.

### AI-assisted development workflow tutorials

- 🤖 [Plug llm-shared into your project](tutorials/01-plug-llm-shared-into-your-project.md)
- 📝 [From draft note to settled requirement](tutorials/02-from-draft-to-settled-requirement.md)
- 🔁 [Run the implement chain on one plan step](tutorials/04-run-the-implement-chain.md)
- 🤖 [Run your first specification review](tutorials/09-run-your-first-specification-review.md)
- 🤖 [Run your first implementation code review](tutorials/10-run-your-first-implementation-code-review.md)

### Additional utilities tutorials

- 🧪 [Your first groundhog walk](tutorials/03-your-first-groundhog-walk.md)
- 📊 [Prepare your first release from develop](tutorials/05-prepare-a-release-from-develop.md)
- 📊 [Audit sensitive Git history for the first time](tutorials/06-audit-sensitive-history.md)
- 📊 [Generate the Git history diagrams](tutorials/07-generate-git-history-diagrams.md)
- 📊 [Protect your first repository from sensitive commits](tutorials/08-protect-your-first-repository.md)

## 🧭 How-to guides

Recipes for a precise goal, for readers who already know the basics.

### AI-assisted development workflow guides

- 📝 [Split a mixed draft into requirements](how-to/split-a-mixed-draft.md)
- 🔁 [Answer a review round](how-to/answer-a-review-round.md)
- 🔁 [Explain and decide remaining questions](how-to/explain-undecided-questions.md)
- 🔁 [Run pw from any shell](how-to/run-pw-from-any-shell.md)
- 🤖 [Keep project docs in sync with the code](how-to/update-project-docs-from-code.md)
- 🤖 [Enable independent review mode](how-to/enable-independent-review-mode.md)
- 🤖 [Run a specification review](how-to/run-specification-review.md)
- 🤖 [Run an implementation code review](how-to/run-implementation-code-review.md)
- 🤖 [Inspect independent review status](how-to/inspect-independent-review-status.md)
- 🤖 [Read review results and continue](how-to/read-independent-review-results-and-continue.md)
- 🤖 [Recover an independent review](how-to/recover-an-independent-review.md)
- 🤖 [Pause and resume a working session](how-to/pause-and-resume-a-session.md)

### AI-environment compatibility

- 🤖 [Link the skills into Codex](how-to/link-the-skills-into-codex.md)
- 🤖 [Use the skills from Google Antigravity](how-to/use-the-skills-from-antigravity.md)
- 🤖 [Add scaffolding for another LLM](how-to/add-an-llm-adapter.md)
- 🤖 [Pick up skill edits without restarting](how-to/pick-up-skill-edits-without-restarting.md)

### Additional utilities guides

- 🧪 [Enable the shared lifecycle gate](how-to/enable-shared-lifecycle-gate.md)
- 🧪 [Enable the shared process audit](how-to/enable-shared-process-audit.md)
- 🧪 [Validate shared pytest compatibility](how-to/validate-shared-pytest-compatibility.md)

- 🤖 [Create a coherent logo family for a project](how-to/create-a-logo-family-for-a-project.md)
- 🧪 [Fix a red groundhog walk](how-to/fix-a-red-groundhog-walk.md)
- 🧪 [Fix a slow test flagged as an outlier](how-to/fix-a-slow-test.md)
- 🧪 [Register groundhog in a project](how-to/register-groundhog-in-a-project.md)
- 🧪 [Set the test lifecycle limits](how-to/set-test-lifecycle-limits.md)
- 🧪 [Split a large file](how-to/split-a-large-file.md)
- 📊 [Group a dirty tree into conventional commits](how-to/group-commits-into-conventional-messages.md)
- 📊 [Settle spelling before a commit](how-to/settle-spelling-before-a-commit.md)
- 📊 [Reword a merge commit from the branch docs](how-to/reword-a-merge-commit.md)
- 📊 [Prepare a release from any branch](how-to/prepare-a-release.md)
- 📊 [Build the Git-history dashboard](how-to/build-the-git-history-dashboard.md)
- 📊 [Install or verify sensitive commit hooks](how-to/install-sensitive-commit-hooks.md)
- 📊 [Sanitize a repository history before publishing](how-to/sanitize-history-before-publishing.md)
- 📊 [Write an activity report](how-to/write-an-activity-report.md)
- 📊 [Rebuild the presentation as PPTX and PDF](how-to/rebuild-the-presentation.md)
- 📊 [Update a Git history diagram](how-to/update-git-history-diagrams.md)
- 🤖 [Serve a Markdown folder as a local website](how-to/serve-a-docs-folder-as-a-website.md)
- 🤖 [Trim an exported conversation](how-to/trim-an-exported-conversation.md)
- 🤖 [Set up the shared Python tools](how-to/set-up-shared-python-tools.md)

## 📖 Reference

Exact descriptions of commands, formats, files, and supported behavior.

### AI-assisted development workflow reference

- 🤖 [Markdown checker](reference/markdown-checker.md)
- 🤖 [Skills catalog](reference/skills-catalog.md)
- 🔁 [pw launcher](reference/pw-launcher.md)
- 📝 [Artifact files and naming conventions](reference/artifact-files.md)
- 🤖 [Independent review mode contract](reference/independent-review-mode-contract.md)
- 📝 [Question decision scanner and progress](reference/question-decisions.md)
- 🤖 [Session journal command](reference/session-journal-command.md)
- 📝 [Document templates](reference/templates.md)
- 🤖 [Writing and agent rules](reference/writing-rules.md)
- 🤖 [Repository layout and AI entry points](reference/repository-layout.md)
- 🤖 [Automation and direct-invocation ownership](reference/automation-and-direct-invocation.md)
- 📊 [Version sources and release ranges](reference/version-sources.md)
- 📊 [Changelog management: changelog, fixes, uc and uvf](reference/changelog-management.md)
- 📊 [Build release lifecycle: brel, uver, crel and the build.bat contract](reference/build-release-lifecycle.md)
- 📊 [git-cliff provisioning and the gcliff launcher](reference/git-cliff-provisioning.md)

### Additional utilities reference

- 🤖 [Project logo prompt template and asset conventions](reference/project-logo-prompt-template.md)
- 🤖 [Aliases and bin launchers](reference/aliases-and-launchers.md)
- 📊 [Commit message format](reference/commit-message-format.md)
- 📊 [Spell check command](reference/spell-check-command.md)
- 🧪 [ghog commands and exit codes](reference/ghog-commands-and-exit-codes.md)
- 🧪 [Test lifecycle limits](reference/test-lifecycle-limits.md)
- 📊 [Prepare-release scenarios](reference/prepare-release-scenarios.md)
- 📊 [Prepare-release planner command](reference/prepare-release-planner.md)
- 📊 [Sensitive replacement-rules format](reference/sensitive-replacement-rules.md)
- 📊 [Sensitive commit hooks](reference/sensitive-commit-hooks.md)
- 📊 [Sensitive-history scanner command](reference/sensitive-history-scan.md)
- 📊 [Git-history diagram generator](reference/git-history-diagram-generator.md)
- 🤖 [Trim-thinking command](reference/trim-thinking-command.md)
