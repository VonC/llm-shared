# Review-state transfer command

<img src="../assets/logo-llm-shared-transparent.png" alt="" width="200" align="right">

🤖 `bin\review_state_transfer.bat` runs
[`tools/review_state_transfer.ps1`](../../tools/review_state_transfer.ps1).
The `reviewstate` Doskey alias forwards to that launcher.

## Invocation model

The launcher uses its own path to find the script. It requires Windows
PowerShell 5.1 or later, Git with `--pathspec-from-file` support, and Windows
robocopy. Git must be available on `PATH`; the tool uses no Python environment.
`-Help` prints the full command help without requiring a configured workspace.

For the task sequence, use
[Transfer private review state between computers](../how-to/transfer-review-state-between-computers.md).

## Transfer parameters and defaults

The defaults retain the tested four-checkout UPT profile. Override the profile
parameters for another workspace or private repository.

| Parameter | Default and behavior |
| --- | --- |
| `-Mode` | `Snapshot` or `Restore`; default `Snapshot` |
| `-ProjectsRoot` | `%PROG%\git`; `-SourceRoot` remains an alias |
| `-Projects` | `llm-shared;llm-shared_sibling_release_tooling;sample-project;sample-project_sentinel`; accepts semicolon-separated direct checkout folder names from CMD, or a PowerShell string array |
| `-RepositoryRoot` | `UPT-review-state` under `ProjectsRoot` |
| `-OriginUrl` | `https://github.com/VonC/UPT-review-state.git`; adds origin when absent and preserves an existing origin |
| `-GitUserName` | `VonC`; configures `user.name` only when creating the local state repository |
| `-GitUserEmail` | `vonc@laposte.net`; configures `user.email` only when creating that repository |
| `-ModifiedSince` | `2026-12-10`; inclusive local `LastWriteTime` cutoff at midnight, with no upper limit; Snapshot only |
| `-Bundle` | Creates `<RepositoryRoot>.bundle` after Snapshot |
| `-DryRun` | Validates and reports without copying files, configuring Git, or committing |
| `-Help` | Prints the full command help and exits |

An alternate profile can use:

```bat
reviewstate -Projects "first-repo;second-repo" -OriginUrl https://github.com/your-account/private-reviews.git -GitUserName "Your Name" -GitUserEmail you@example.com -ModifiedSince 2026-12-10
```

Empty names, duplicate names, path traversal, and names containing directory
separators are rejected before creating the state repository. Every named
checkout must be a direct child of `ProjectsRoot`.

## Snapshot selection and staging contract

Snapshot validates the named review trees, copies eligible files, and stages
an explicit UTF-8, NUL-delimited list of literal file paths. Git hashes the
selected files; it does not run a broad `git add` over older copied content.
Directory modification times do not exclude newer files inside old folders.

Files outside the selection are removed from the Git index. Older and excluded
local copies stay on disk and are ignored. Obsolete included files may be
removed from the dedicated snapshot working directory. Snapshot never changes
the source checkout files or stages source-code changes.

A new repository uses branch `main`, the configured local identity,
`commit.gpgsign=false`, and byte-preserving content settings. Existing
identity and signing settings are retained. The tool accepts a validated
populated snapshot directory whose `.git` was removed. It does not rewrite
existing commit history. Empty selections and checkouts with no eligible files
are valid.

## Folder and archive exclusions

Folder patterns apply case-insensitively at every depth and are skipped before
traversal. Matching files are not treated as directories:

```text
a.alm*
a.tmp*
a.submodule*
a.docs-refresh*
usr*-published-inspect
release-*-preparation
pymupdf-*-lab
presentation-alm-decklight
docs-publication
redered
patched
```

Archive file patterns are also case-insensitive at every depth:

```text
*.tar
*.tar.gz
*.zip
*.gz
*.gzip
```

The exclusions apply to validation, copy, backup, restore, local ignore rules,
and snapshot staging. Previously indexed excluded paths are untracked on the
next Snapshot. A directory such as `ordinary.zip` can still contain included
review files.

## Restore input and preservation contract

Restore requires a committed snapshot and an index matching `HEAD`. It
materializes the index inside `.git/upt-review-transfers/<id>/incoming`
with content conversions disabled, so CRLF checkout settings do not change
artifact bytes. It finishes all existing-file backups before the first copy
into a target checkout.

The target receives new or changed included files. Restore never deletes local
files, including files before the snapshot cutoff and recent files absent from
the incoming selection. A received deletion is not propagated to a checkout.
Excluded content is left in place. Each restore directory contains
`before/<checkout>/.reviews`, `incoming/<checkout>/.reviews`, and `restore.json`.

## Transfer boundaries and diagnostics

Only `<checkout>/.reviews/**` is versioned. Custom artifact homes configured
through `.review-artifacts.ini`, agent conversation databases, and project
changes outside `.reviews` are outside this tool's scope. Included links and
nested `.git` entries are refused; excluded folders may contain them.

The tool never creates a GitHub repository and never pushes, pulls, or clones.
Bundles contain full Git history, including files committed before an
exclusion or date cutoff was introduced. Embedded absolute paths in review
artifacts are preserved; resuming an exchange may need separate relocation.

Timestamped phases report selection counts and sizes, scanning progress, copy
results, Git arguments, elapsed time, and exit codes. Staging prints file paths;
bundle creation prints Git progress. Successful commands exit zero, and
validation, copy, or Git failures return a nonzero exit status.

## Acceptance checks

Run the standalone Windows acceptance suite from the repository root:

```bat
tests\acceptance\review_state_transfer\lab.bat
```

It uses temporary fixtures and a local bare Git remote to check date boundaries,
exclusions, exact bytes, backups, transfers in both directions, and launcher
arguments. It leaves the real checkout review data untouched and prints the
retained fixture and log locations.
