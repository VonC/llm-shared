# Resume interrupted reviews

Use this instruction when a user asks to resume an interrupted specification or
code review. This is the only public resume entry point: do not create or call
a shell `rvw_resume` command.

The bare user request `resume` authorizes automatic ownership pickup after the
role and identity gates pass. Do not ask for a token, generation, new-session
declaration, pickup directive, or reclaim choice. Preserve role-session
isolation from `instructions/review-requestor.md` throughout this workflow.

## Inspect the interrupted review

For a directly invoked unmarked Windows review resume, record the attempt
before inspection or a role question. From the checkout run
`& "<LLM_SHARED_DIR>\bin\resume_paused_manual.bat" --command 'review-resume' --host <claude or codex>`.
When the invocation selects a single role, pass `'review-resume reviewer'`
or `'review-resume requestor'` as the command. Leave ambiguous selections
unqualified. A reviewer-only continuation leaves a non-reviewer pause
available. Stop on a helper failure. A role restored from a parent
`resume-session` uses that parent's attempt or marked reservation.

Read [`../rules/run_commands.md`](../rules/run_commands.md), then run the
shared launcher from the caller repository:

```powershell
& "<LLM_SHARED_DIR>\bin\review_exchange.bat" migration-check
```

When migration check reports `migration-required`, run
`migrate-artifacts`, repeat `migration-check`, and stop on `blocked` or any
non-ready recheck. Read the final inspection result as typed JSON: do not infer
an exchange, role, or next action from filenames or prose.

Only after a ready recheck, run `resume-inspect`. Supply the invoked adapter's
schema-validated `llm_nature` as `--trusted-host-hint` when it names a known
host. Shared adapters under `.agents/` declare `unknown` because several hosts
can load the same file. For `unknown`, omit the hint on both `resume-inspect`
and `claim` so each command detects the host from its environment. Do not infer
a model from its protocol role. Supply `--role requestor` or `--role reviewer` only
when the user selected that role.

With `--role reviewer` and no selected document, inspection returns only
pending or abandoned requests that need reviewer work. A single request
continues automatically through its identity and ownership gates; several
such requests require a choice. With none, follow `wait-any-request` without
claiming an answered exchange. Requestor convergence gates and other
requestor-owned phases are not reviewer choices. Do not add those exchanges
back into the menu or offer global waiting as a competing choice when one
pending request has been selected automatically. Explicit document selections
remain exact; damaged or stopped evidence still blocks inspection. An answer
publication in progress also blocks discovery until it finishes.

## Continue the selected review role

`role-selection-required`, `confirmation-required`, and
`exchange-selection-required` require the stated human choice. Once inspection
returns `ready`, continue without another confirmation:

For multiple exchanges, show the returned candidates and use the human's
selection as `--document <returned-document>` on inspection and claim. Carry
the returned `--implementation-step` for code exchanges sharing a plan. For a
role conflict show both natures and all returned evidence and ask `Override`
or `Stop`; only an explicit `Override` permits `--override` for this attempt.
With Override, pass `--override` to both `resume-inspect` and `claim`: the
claim then records this LLM for the role in coordination and logs the replaced
one in the transcript, so later publications of either role succeed.
Stop on blocked, inconsistent, interrupted, or escalated evidence.

For every selected concrete live exchange, run automatic `claim` before
dispatching the role. Copy the document, round and occurrence from inspection:

```powershell
& "<LLM_SHARED_DIR>\bin\review_exchange.bat" claim --document <document> --role <role> --round <round> --occurrence <occurrence>
```

Carry the same known host hint and approved override into this call. If the
session already holds a capability, pass its paired `--ownership-generation`
and `--ownership-token`; repeating the claim with that valid pair is
idempotent. If that pair is stale, or absent, claim performs lease-independent pickup even with a fresh
lease. Keep the returned pair only in the session and pass it to every later
fenced command. Never save it to files, environment variables, or transcripts.
If the selection changed, inspect again; do not guess a new identity. A claim
does not authorize the human convergence choice or a commit.

Intact expired leases do not stop global waiting or selected resume. The
support operations accept lease-only abandonment while retaining migration,
damaged-artifact, identity, and locked selection gates. A global reviewer leaves
expired answers and requestor-owned work untouched and keeps waiting; only a
pending or abandoned request is eligible for its atomic claim.

Dispatch the action from the successful claim (or idle inspection):

- `review-request` routes to the matching specification or code reviewer.
- `wait-exact-answer` routes to the matching requestor's exact answer wait.
- `continue-requestor` routes to the requestor's owned action.
- `follow-workflow` runs and follows `pw skill`.
- `wait-any-request` runs the quiet watcher below using the host-specific transport.

For a global reviewer wait, run this command once, retaining its execution
handle and final JSON without an external protocol polling loop:

```powershell
& "<LLM_SHARED_DIR>\bin\review_exchange.bat" wait-any-request
```

Apply the [quiet-wait transport rules](../rules/run_commands.md#quiet-waits-preserve-model-quota).
Codex must use an attached wait: keep the assistant turn active, continue
awaiting the same execution if the tool yields, and process its final JSON
immediately. Do not send a final response or wait for another user message
while the watcher runs. Claude may return chat control with a background
watcher and resume through its supported completion notification. Use the
longest permitted transport interval; do not add idle status polling or
restart the watcher on a transport timeout.

For a user-requested status check during a Codex attached wait, follow
[status-check isolation](review-status-command.md#codex-status-check-isolation).
Keep the watcher and capability in the waiting session; give the status helper
no active conversation context and resume the same attached wait afterward.

The command emits no idle output. `found` exits 0 and includes the session-only
ownership capability; `ambiguous` and `cancelled` exit 3; invalid input and an
operational failure exit 2. A graceful host or console interruption is
`cancelled`; a hard process kill may produce no result. Keep the watcher and
its result in the host-managed session, without a durable waiter service or
persisted ownership capability. Do not start writer work from a reviewer route
or use a requestor route to consume an arbitrary future request.

On `found`, retain the returned capability. Run `resume-inspect` for the
selected document and step with `--role reviewer` and the same host hint.
Apply the selected-role identity gate, including Override or Stop when needed,
then run `claim` with the returned capability pair for idempotent identity
completion. Never issue an unqualified pickup for a request already claimed
by this wait. Use the selected candidate's
family, document, umbrella, step, round, and occurrence to enter its existing
reviewer instruction, and run exact `status` to obtain `paths.request`. The
reviewer reads only that current request. After every answer, including an
intermediate answer or convergence, enter `wait-any-request` again. Never
start a requestor or run `pw skill` from a reviewer route.

A requestor enters its specification or code requestor instruction with the
selected exact context and capability. It consumes an available answer,
waits for that exchange's exact answer, presents an existing convergence gate,
or resumes an already authorized owning action according to durable status.
At a specification convergence gate, first reconcile any selected or saved
[question-explanation phase](explain-undecided-questions.md). Resume its
pending explanation/decision with the original starting index, or initiate
its authorized follow-up review when all questions are decided. An existing
replacement round takes precedence over a stale note saying review is still
required. Do not replace this continuation with a generic convergence menu.
After exchange release, run and follow `pw skill` immediately. Never consume
an arbitrary request or start a reviewer from a requestor route.
The one exception is a release through `complete` after an authorized `Commit`
or `Consolidate`: make sure the working tree is empty, proposing a
`group-commits-msg` `a.commit` for any leftover change, then
apply [`push-before-next-step.md`](../rules/push-before-next-step.md), then print
the `pw progress` report with its next step and stop, as the requestor instruction
describes.

## Continue a marked review role

A human-launched bulk resume types `review-resume --resume-paused <marker>`
into a routed reviewer pane, and a marked `resume-session` routes its
requestor here with its own marker. The marker selects the exchange and the
role: ask no role, exchange or consent question. When inspection reports a
role conflict for that role, the valid marker authorizes `--override` for
this attempt only; pass it to both `resume-inspect` and `claim`.

Run the migration check and `resume-inspect` as above with the marker's role.
Record the absolute receiving checkout before entering the artifact home.
Immediately before `claim`, validate the command received in this pane with
that checkout. For a reviewer, use the matching host line below. Preserve
the leading slash in Claude and the literal dollar sign and namespace in Codex.
For a requestor routed here by a marked `resume-session`, use the original
[`resume-session` validator command](resume-session.md#resume-from-a-marked-bulk-launch).

```powershell
# Claude
& "<LLM_SHARED_DIR>\bin\resume_paused_validate.bat" --command '/review-resume --resume-paused <marker>' --host claude --project-root '<receiving-checkout>'

# Codex
& "<LLM_SHARED_DIR>\bin\resume_paused_validate.bat" --command '$llm-shared:review-resume --resume-paused <marker>' --host codex --project-root '<receiving-checkout>'
```

On exit 0, claim with the marker. For Codex, keep the TUIOS pane UUID and launch
ID from the first validation. Repeat the same validation with the same receiving
checkout and append `--carried-session <session_id> --carried-launch-id <launch_id>`.
Pass those values to the claim as well.

```powershell
& "<LLM_SHARED_DIR>\bin\review_exchange.bat" claim --document <document> --role <role> --round <round> --occurrence <occurrence> --resume-paused-marker <marker> --carried-session <session_id> --carried-launch-id <launch_id>
```

Under the transition lock, the claim rebuilds the assignment from the current
prompt, routing and locked exchange, requires the receipt that consumed the
prompt, and matches the receiver pane and exact dispatch to the preceding ownership generation. A counterpart needs its requestor's receipt. A reviewer resuming its own saved prompt needs its own receipt. The claim records the marked binding with its new generation. Any change refuses
before a write. On a refusal of either command, print
`resume-paused <launch_id> failed` first, then the reasons, and stop without a
fallback consent question. On success, keep the capability in the session,
begin the final response of a stopping turn with
`resume-paused <launch_id> claimed g<generation>`, and dispatch the claimed
action as [the selected review role](#continue-the-selected-review-role)
describes. The marker grants no capability, commit or convergence choice, and
never waives damaged evidence.
