# Aliases and bin launchers

<img src="../assets/logo-llm-shared-transparent.png" alt="" width="200" align="right">

<!-- markdownlint-disable MD013 -->

🤖 The Doskey aliases loaded by `senv.bat` plus the `bin\*.bat` launchers
they wrap. The aliases exist only in an interactive `cmd`; the launchers
work from any shell — each self-locates the llm-shared folder and its
bundled Python from its own path.

## Invocation model

Aliases are primarily human shortcuts in an interactive shell. AI workflows use
the full launchers so behavior does not depend on session-local alias state.
Call either form directly for an intentional standalone operation or to diagnose
the corresponding launcher.

## 🧰 Workflow aliases

| Alias | Runs | Purpose |
| --- | --- | --- |
| `pw` | `bin\prompt_workflow.bat` | next-step prompt through menu, `handoff`, or `skill`; stateless path lookup through `document` |
| `pwp` | `bin\prompt_workflow.bat progress` | `pw progress`, forwarding any extra argument |
| `gcmp` | `bin\gcmp.bat` | write `a.diff`, clear `a.commit`, build the `/group-commits-msg` prompt to the clipboard |
| `gcba` | `bin\gcba.bat --root-a-commit` | validate `a.commit`, then replay the grouped commits |
| `grmc` | `scripts\update-merge-commit-msg\git-reword-merge.sh` | rewrite the current merge commit from `a.commit` |
| `gp` | `git push` | push shortcut |
| `brel` | `tools\dev_workflow\t_build.bat rel` | release build: drop `-SNAPSHOT`, commit, tag `vX.Y.Z`; [`bin\release.doskey`](#release-aliases) redefines it once loaded |

## Codex skills link

| Alias | Runs | Purpose |
| --- | --- | --- |
| `llmup` | `bin\codex_skills_link.bat` | validate `.agents\llm-shared` and its clone-relative redirects, check that `%USERPROFILE%\.agents\skills` links to its `skills` folder, create that link with `--create` |

`llmcodexupgrade` is the same alias under its former name. The launcher
self-locates its clone from its own path, ignoring an inherited
`LLM_SHARED_DIR`, since the link must target that clone, and runs
`tools\codex_skills_link.py` with the llm-shared Python from `venvs\`. It
never writes inside the clone and runs no `codex` command. See
[Link the skills into Codex](../how-to/link-the-skills-into-codex.md).

| Option | Effect |
| --- | --- |
| `--create` | create the link when `.agents\skills` is absent or an empty folder: a junction on Windows, a symbolic link elsewhere |
| `--home <folder>` | home folder holding `.agents\skills`, the current user's home by default |
| `--codex-home <folder>` | folder holding the Codex `config.toml`, `CODEX_HOME` by default, else `<home>\.codex` |

The run validates the package first and stops there when it is invalid. It
then checks the link, and last warns, without changing the exit code, when
`config.toml` still enables an `llm-shared@<marketplace>` plugin, printing the
`codex plugin remove` command that removes it.

| Exit | Meaning |
| --- | --- |
| `0` | the package is valid and the link targets this clone's skills |
| `1` | the package is invalid; the link is not checked |
| `2` | no link yet, the folder is absent or empty: run again with `--create` |
| `3` | refused, nothing changed: the folder holds other content, links to another folder, or would sit inside the clone |
| `4` | the link could not be created, or does not read back as created |
| `5` | usage error, or the launcher found no llm-shared Python |

A new Codex thread lists the clone's current skills with no further command.

## 🧪 Test aliases (all backed by ghog)

| Alias | Runs | Purpose |
| --- | --- | --- |
| `ghog` | `bin\ghog.bat` | check and affected tests by default; `day --full=pass\|cov\|speed` adds the selected full gate |
| `ptr` | `ghog full` | selected suite at speed by default; rebuild testmon in default sequential mode |
| `pta` | `ghog affected` | testmon-selected tests with appended coverage |
| `ptanc` | `ghog affected --no-cov` | the fast focused pass, coverage off |
| `pts` | `ghog single <test files>` | named files in focus, compared with the last full-run baseline |
| `ghdy`, `gha`, `ghc`, `ghf`, `ghs` | `ghog day`, `affected`, `check`, `full`, `single` | define `GHOG_SENV_LIVE` to stream environment setup output |
| `tagl` | `tail -f "%PRJ_DIR%\a.ghog.log"` | follow the current project's ghog log; takes no argument |
| `c` | `bin\python_check.bat` | the compile, lint and big-file gate on its own |
| `ruffc` | `ruff check` | lint right after code generation |
| `covg` | `bin\covg.bat` | map uncovered lines to functions, build a test-writing prompt |

## 📋 Clipboard aliases

| Alias | Runs | Purpose |
| --- | --- | --- |
| `tth` | `bin\tth.bat` | trim an exported Claude or Codex conversation to the ask, the opening, and the closing answer of every turn, back to the clipboard |

`tth` reads the clipboard when it gets no file argument, and always publishes
its result to the clipboard. It always drops every line before the first prompt
stamped with today's date, and takes an optional `YYYYMMDD` date to match a
second day, so `tth 20260903` trims the clipboard and `tth export.md 20260903`
trims a file; the alias forwards every argument. See
[the trim-thinking command reference](trim-thinking-command.md).

## ⚙️ Other public launchers

| Launcher | Wraps | Purpose |
| --- | --- | --- |
| `wac.bat` | `tools\wrap_commit.py` | reflow and format a commit message (`--no-delimiters` for a single message) |
| `oqm.bat` | `tools\open_questions_md.py` | manage open-questions sections: `--create`, `--strip`, `--append` |
| `question_decisions.bat` | `tools\question_decisions.py` | read-only JSON report of explicit user decisions, next and last undecided questions; optional `--after Qxx`; [contract](question-decisions.md) |
| `program_status.bat` | `tools\program_status.py` | report the agent's state to its terminal with OSC 7501 (`blocked --kind question` while a decision waits, then `working`, `done`, `idle`, `error` or `clear`); writes to the agent's own console, not the captured output; exit 3 when no terminal is reachable; [rule](../../rules/interactive_menu.md) |
| `session_journal.bat` | `tools\session_journal.py` | the only writer of the private session journal: `plan --add FILE` checks the new content in memory and writes nothing to the journal, then a separate `apply --manifest FILE` replaces it after a backup; exit 2 when refused; [reference](session-journal-command.md) |
| `spellcheck.bat` | `tools\spell_check.py` | `check FILE.md...` lists the words VS Code's Code Spell Checker would report (merged user, workspace and folder `cSpell` settings, installed language dictionaries), exit 1 when any; `add-words WORD...` adds accepted words to `.vscode/settings.json`; [rule](../../rules/spelling.md), [reference](spell-check-command.md) |
| `new_draft.bat` | `tools\new_draft.py` | rename a draft and create its effort branch or worktree |
| `ghd.bat` | `tools\git_history_dashboard\build.py` | build the commit-history dashboard |
| `sensitive_history_scan.bat` | `tools\sensitive_history\sensitive_history_scan.py` | report sensitive terms across commit, tag, path, and blob history |
| `git_history_diagrams.bat` | `tools\git_history_diagrams\generate_git_history_diagrams.py` | generate or check the prepare-release SVG histories |
| `mds.ps1` | `tools\serve_docs\serve_docs.py` | serve a markdown folder as a local website and open the browser (PowerShell so Ctrl-C stops it without cmd's terminate-batch question) |
| `tth.bat` | `tools\trim_thinking_cli.py` | trim an exported conversation from a file or the clipboard, result to the clipboard |
| `copy_conversation.bat` | `tools\copy_conversation.py` | render the running Claude or Codex session unwrapped, trim it as `tth` does, and put it under a `<tab title>:` line in the clipboard; the `copy-conversation` skill calls it |
| `python_check.bat` | vulture, big-file check, `enforce_eof.py` | the check station of the walk |
| `python_check_types.bat` | type checking | the typing gate |
| `ghog_cycle.bat` | `bin\ghog.bat` | activate once for a sequence; default `day` alone, following level selection; stop at the first nonzero exit |
| `prj_path_sum.bat` | `sha256sum.exe` | check or update the `a.prj.path.sum` environment fingerprint in the review artifact home (`.reviews`) |
| `commit-plan-check.bat` | `tools\commit_plan_check.py` | read-only readiness verdict for the root `a.commit` against the staged set, `--format json` for machine use |
| `rvw_status.bat` | `tools\review_status_cli.py` | migration-aware schema-2 status for every active review without resuming it |
| `review_exchange.bat` | `tools\review_exchange_cli.py` | shared review state, publication, wait, confirmation, and recovery operations |
| `spec_review_request.bat` | specification request renderer | build a specification-review request and transcript summary |
| `spec_review_answer.bat` | specification answer renderer | build a specification-review answer and transcript summary |
| `code_review_request.bat` | code request renderer | capture the reviewed index and build a code-review request |
| `code_review_evidence.bat` | code evidence CLI | capture, compare, retain, and retire immutable review evidence |
| `code_review_answer.bat` | code answer renderer | validate evidence and build a code-review answer |

The `shscan` alias calls `sensitive_history_scan.bat --root "%PRJ_DIR%"`.
A plain `--output` file name such as `a.sensitive.history-scan.local.md` lands
in the review artifact home (`.reviews`); a path with a directory part is
written where it points and must be Git-ignored.

The `ghdiag` alias calls `git_history_diagrams.bat`. Use `ghdiag --check` to
verify that committed history diagrams match their declarative scenarios.

`prj_path_sum.bat check` returns `0` when the current PATH fingerprint matches,
`1` when it is missing or changed, and `2` when a comparison cannot be made.
Both nonzero outcomes mean environment setup should proceed. `update` stores
the current fingerprint. For projects whose `senv` switches Python, the check
also verifies that `VIRTUAL_ENV` and `UV_PROJECT_ENVIRONMENT` point into the
project. The helper is available for consuming project setup scripts; this
repository's `senv.bat` does not call it.

## 🚀 Release foundation launchers

The v0.14.0 release foundation has two batch launchers and one native entry.
All three run the same Python bootstrap with this checkout's recorded
interpreter. These operations are shipped: `version` and `versions` (see
[Version sources](version-sources.md)), `changelog` and `fixes` (see
[Changelog management](changelog-management.md)), and `pre`, `post`, `snapshot`,
`recover`, `status` and `cleanup` (see
[Build release lifecycle](build-release-lifecycle.md)). The alias launcher has
one more, `build`. Any other operation name ends with status 2,
`Release operation '<name>' is unavailable in this tooling checkout`. The
public statuses are 0, 1, 2 and 3.

| Entry | Runs | Project selection |
| --- | --- | --- |
| `bin\release_workflow.bat <operation> ...` | bootstrap with `--entry-kind explicit-batch` | explicit: `--project-root` or `--project-root-env` is required |
| `bin\release_alias.bat <operation> ...` | bootstrap with `--entry-kind alias-batch` | discovered from the caller's current directory when no root is given |
| `<interpreter> -I -X utf8 tools\release_workflow\bootstrap.py --entry-kind explicit-native -- <operation> ...` | the same bootstrap, without cmd | explicit, as for `release_workflow.bat` |

`<interpreter>` is the `Scripts\python.exe` of the environment named on the
second line of `venvs\release-runtime.v1.txt`. Each launcher locates the
checkout from its own path and changes neither the current directory nor the
caller's variables. That path may contain spaces, non-ASCII letters, `%`, `^`,
`!` or `&`. From a cmd script, start such a launcher directly, or `pushd` to
its folder and `call .\release_workflow.bat`: `call` doubles a caret inside a
quoted path, and cmd then cannot find the launcher.

| Option | Value | Rule |
| --- | --- | --- |
| `--project-root <path>` | a worktree root | relative to the caller's current directory; resolved to the physical worktree |
| `--project-root-env <NAME>` | a variable name | the launcher reads that variable once; conflicts with `--project-root` |
| `--input-file <path>` | a UTF-8 file | relative to the selected project root, not to the current directory |
| `--input-file-env <NAME>` | a variable name | the variable holds the input path; conflicts with `--input-file` |
| `--input-stdin` | none | read the whole standard input as UTF-8 |
| `--text <text>` | free text | native entry only; the batch launchers refuse it |
| `--non-interactive` | none | never prompt, even on a console |

Each option that takes a value may appear once; a repeated one is refused,
even with the same value. At most one payload source is accepted. A variable name must match
`[A-Za-z_][A-Za-z0-9_]*`.

cmd rewrites `%`, `^`, `!` and `"` before the batch launcher sees them, so a
batch argument that still contains one of them is refused. Paths and free
text with such characters are safe through a named variable
(`--project-root-env`, `--input-file-env`), a UTF-8 input file, standard
input, or the native entry. The release automation contract, statuses and
streams are in
[Automation and direct invocation](automation-and-direct-invocation.md#release-foundation-invocation).

## Release aliases

| Alias | Runs | Purpose |
| --- | --- | --- |
| `b` | `bin\release_alias.bat build` | the project's `build.bat`, from any folder of its worktree; `b snap` prepares the next snapshot |
| `br`, `brel`, `uverr` | `bin\release_alias.bat build rel` | release build |
| `gv` | `bin\release_alias.bat version` | current version, title and notes |
| `uver` | `bin\release_alias.bat snapshot` | next snapshot, without a build |
| `crel` | `bin\release_alias.bat recover` | undo a release or a snapshot that stopped half way |

The alias fragment `bin\release.doskey` holds these macros. `senv.bat` does not
load it yet, so `brel` still is the legacy release build of the table above in
this repository. To try the fragment in one console of a project whose
`build.bat` follows the
[consuming build contract](build-release-lifecycle.md#consuming-build-contract),
set `LLM_SHARED_DIR` to this checkout, then:

```bat
doskey /macrofile="%LLM_SHARED_DIR%\bin\release.doskey"
```

`bin\release_alias.bat build` finds the worktree that holds the current
directory, whatever `PRJ_DIR` says, and starts its `build.bat` with the words
that follow, in the same console. It returns that build's own status. It ends
with status 2, before any build, outside a worktree, in one without
`build.bat`, or when a word holds one of the characters a
[build argument](build-release-lifecycle.md#accepted-build-arguments) cannot
hold. `bin\release_workflow.bat` and the native entry do not have this
operation.

## Changelog aliases

| Alias | Runs | Purpose |
| --- | --- | --- |
| `uc` | `bin\release_alias.bat changelog` | refresh, revise, validate or look up the changelog of the worktree holding the current directory |
| `uvf` | `bin\release_alias.bat changelog` | the same command; never prompts for a next snapshot |

The alias fragment `bin\changelog.doskey` holds both macros, each passing its
arguments on with `$*`, so `uc --accept` or `uc v0.13.0` work as the command
does. `senv.bat` does not load it yet. Tokens, options, output and statuses are
in [Changelog management](changelog-management.md).

## git-cliff launcher

| Entry | Runs | Project used for the pin |
| --- | --- | --- |
| `bin\gcliff.bat <git-cliff arguments>` | the bootstrap with `--entry-kind gcliff-batch`, then this checkout's pinned git-cliff | the worktree containing the current directory; the manifest default outside any worktree or without `[git-cliff]` |

`gcliff` is not a release operation. It passes git-cliff's arguments, working
directory, standard streams and environment through, and returns git-cliff's
own status unchanged. Before git-cliff starts, it returns 2 when the tooling is
below the [project's minimum](automation-and-direct-invocation.md#minimum-tooling-version-of-a-project),
and 69 for any other failure, a missing or invalid runtime record included. Its first call in a checkout
downloads the pin, so `bin\gcliff.bat --version` is the warm-up. The same
batch rule applies: an argument still holding `%`, `^`, `!` or `"` is refused
with 69, and such values belong in `cliff.toml`. The alias fragment
`bin\gcliff.doskey` holds the macro `gcliff="%LLM_SHARED_DIR%\bin\gcliff.bat" $*`;
`senv.bat` does not load it yet. Pin selection, cache, proxy, budget variable,
messages and statuses are in [git-cliff provisioning](git-cliff-provisioning.md).

## 📦 Dependency shortcuts

| Alias | Runs | Purpose |
| --- | --- | --- |
| `pcomp` | `tools\uv_run.py lock` | refresh `uv.lock`, cert-aware |
| `pupg` | `tools\uv_run.py lock --upgrade` | bump locked versions, cert-aware |
| `psync` | `tools\uv_run.py sync` | apply the lockfile, cert-aware |

`uv_run.py` picks a TLS strategy (corporate PEM via `SSL_CERT_FILE`, then
`--system-certs`, then default roots) and retries on certificate errors —
useful behind a corporate proxy; plain `uv` skips the retry path.

This repository's `senv.bat` clears `SSL_CERT_FILE` during setup and no longer
copies `UV_CERT` into it. An explicitly configured certificate for `uv_run.py`
must therefore be supplied after that setup.

Related: [Build release lifecycle](build-release-lifecycle.md),
[Run pw from any shell](../how-to/run-pw-from-any-shell.md),
[Independent review mode contract](independent-review-mode-contract.md),
[ghog commands and exit codes](ghog-commands-and-exit-codes.md).
