# Transfer private review state between computers

<img src="../assets/logo-llm-shared-transparent.png" alt="" width="200" align="right">

## Invocation model

🤖 Use `reviewstate` to move selected `.reviews` files between computers through
a private Git repository or a bundle. Restore copies new or changed files and
preserves local files absent from the snapshot.

## Prepare the checkouts and private repository

Stop agents and review jobs on both computers. Update the project checkouts
and create any required Git worktrees before transferring their review state.
Use a Windows CMD console with Git available through your project environment.

The tested default profile uses these folders under each computer's
`%PROG%\git`: `llm-shared`, `llm-shared_sibling_release_tooling`,
`sample-project`, and `sample-project_sentinel`. All checkout folders must exist.
Their `.reviews` directories may be absent on the receiving computer.

Keep `.reviews/` ignored in each project. A `/.reviews/` entry in the local
exclude file keeps the review data out of source-code commits. Locate that
file with `git -C <checkout> rev-parse --git-path info/exclude`; this also
handles linked worktrees.

Create an empty **private** Git repository for the snapshots. The default
profile points to `VonC/UPT-review-state`; use `-OriginUrl` for your own private
repository. The tool configures an absent origin but leaves an existing one
in place. You run every push, pull, and clone yourself.

## Preview and snapshot the sending computer

The launcher resolves its implementation from its own location. These CMD
commands use the default profile and select files modified from December 10,
2026, inclusive, using local modification times:

```bat
"%PROG%\git\llm-shared\bin\review_state_transfer.bat" -Mode Snapshot -ModifiedSince 2026-12-10 -DryRun
"%PROG%\git\llm-shared\bin\review_state_transfer.bat" -Mode Snapshot -ModifiedSince 2026-12-10 -Bundle
```

`reviewstate` is the interactive shortcut after `senv.bat` loads the aliases.
The full launcher also works from PowerShell or another checkout.

Read the selected file count and size in the trace. Git stages that exact
selection, avoiding the hashing of older copied files. Folder and archive
exclusions still apply. The snapshot repository is
`%PROG%\git\UPT-review-state`; the optional bundle is beside it.

Publish the snapshot when using the private remote:

```bat
git -C "%PROG%\git\UPT-review-state" push -u origin main
```

## Receive and restore the other computer

Clone the state repository when it is absent:

```bat
git clone https://github.com/VonC/UPT-review-state.git "%PROG%\git\UPT-review-state"
```

For an existing clone, receive the next snapshot instead:

```bat
git -C "%PROG%\git\UPT-review-state" pull --ff-only
```

Preview and apply the committed selection:

```bat
"%PROG%\git\llm-shared\bin\review_state_transfer.bat" -Mode Restore -DryRun
"%PROG%\git\llm-shared\bin\review_state_transfer.bat" -Mode Restore
```

Restore backs up existing included files before changing any checkout. It
copies the snapshot over the local `.reviews` directories without deleting
files. Older local files and local files absent from the snapshot remain.
Do not pass `-ModifiedSince` to Restore: the snapshot already records the
selected files, and Git checkout timestamps do not describe their original age.

## Transfer a bundle without a remote

Copy `UPT-review-state.bundle` to the other computer. To start a new state
checkout from that file, run:

```bat
git bundle verify C:\Transfer\UPT-review-state.bundle
git clone C:\Transfer\UPT-review-state.bundle "%PROG%\git\UPT-review-state"
```

Run the same Restore preview and apply commands. If a state checkout already
exists, clone into another directory and pass that path with `-RepositoryRoot`.
This keeps its existing history and files available for inspection.

## Send later work back to the first computer

Run Snapshot on the computer where you continued working. With a private remote,
push its state repository, then pull it on the other computer and run Restore.
For a bundle-only transfer, run Snapshot with `-Bundle`, copy the new bundle back,
and clone it into a fresh state directory before running Restore with that
`-RepositoryRoot`. A clone made from a bundle has that file as its origin;
do not use the push command for this route.
Snapshot reflects the current selection in Git, including removed paths;
Restore deliberately preserves local files absent from the received selection.

## Recover a previous local version

The restore trace prints a directory under
`UPT-review-state\.git\upt-review-transfers\<id>`. Its `before` directory
contains the previous included review files, `incoming` holds the exact restore
input, and `restore.json` records the commit and previously present directories.
Copy the required previous files from `before\<checkout>\.reviews` back into
that checkout. These backups stay local to the state repository.

For alternate project names, Git identity, every default and exclusion, and
transfer limits, see the [review-state command reference](../reference/review-state-transfer.md).
