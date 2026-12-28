# Build release lifecycle

<img src="../assets/logo-llm-shared-trail-transparent.png" alt="" width="200" align="right">

<!-- markdownlint-disable MD013 -->

A release is one transaction around a project's own build: the engine prepares
the release commit and an annotated tag, the project's gate runs, and the
result either validates the tag or undoes everything the engine wrote. This
page describes the commands, what a project's `build.bat` must do to take part,
and how a person ends a release that stopped half way. The launchers and their
selector rules are in
[Aliases and launchers](aliases-and-launchers.md#-release-foundation-launchers).

## Invocation model

A person types `brel`, `b snap`, `uver` or `crel`, or runs `build.bat`
directly. `pre` and `post` are for `build.bat` only: `pre rel` refuses to start
outside a command processor that belongs to that build. An automation starts
`build.bat rel --non-interactive`, then reads the outcome with `status`; see
[Outcome of one attempt](#outcome-of-one-attempt).

llm-shared's own `build.bat` and the other consuming projects do not follow
this contract yet: installing it in each project is a later part of the release
tooling work.

## Lifecycle commands

| Command | Words | Options | Asks in a console | Typed as |
| --- | --- | --- | --- | --- |
| `pre` | `rel`, `snap` with an optional level, `prj_error`, then the project's build arguments | `--allow-unrelated-dirty`, `--allow-modified-tooling`, `--invocation <id>`, `--admission-file <path>`, the input options | whether to release with a modified tooling; for `snap`, the level, the title and the notes | `b`, `brel` |
| `post` | the gate's status, an integer | `--transaction <id>` | whether to delete the files of the release it just validated | through `build.bat` |
| `snapshot` | `patch`, `minor`, `major` or `X.Y.Z-SNAPSHOT` | `--invocation <id>`, `--admission-file <path>`, the input options | the level, the title and the notes | `uver` |
| `recover` | none | none | only whether to remove an abandoned lock | `crel` |
| `status` | none | `--invocation <id>` | nothing | no alias |
| `cleanup` | none | `--listing <handle>`, `--accept`, `--discard` | whether to delete the listed files | no alias |

`--non-interactive` is accepted by all of them. A question never waits in that
form: a missing level, or a modified tooling without its option, ends with
status 2, and nothing is deleted. The input options are `--input-file`,
`--input-file-env` and `--input-stdin`.

An invocation identifier and a cleanup handle have the same form: 8 to 64
lowercase letters, digits or hyphens. Any other spelling is refused with
status 2.

### Words read by pre

| Words | Meaning |
| --- | --- |
| none, or only build arguments | ordinary build |
| `rel`, with or without build arguments | release; the arguments reach the gate |
| `prj_error` | the gate ends as failed, whatever its own result |
| `snap`, `snap minor`, `snap 0.16.0-SNAPSHOT` | next snapshot; neither the gate nor `post` runs |
| `snap` with `rel`, `prj_error` or a build argument | refused, status 2 |
| `rel` or `snap` twice | refused, status 2 |
| a word starting with `rel_title` | refused, status 2: the title comes from `version.txt` only |

Every other word is a build argument, even when it looks like an option. It
keeps its place and its spelling in `build_params`.

## Statuses of the lifecycle

| Release outcome | Status |
| --- | --- |
| `validated`: the gate passed and the tag ends with `[valid]` | `0` |
| `restored`: the gate or `pre` failed, and the project is as it was before | `1` |
| `unvalidated`: the gate passed, but the project no longer is the release that was prepared; its tag stays unvalidated | `1` |
| `unresolved`: the gate passed, but the tag is missing or is another one | `1` |
| `incomplete`: something could not be put back, or was changed since | `3` |
| refused before the first write | `2`, or `1` when another operation holds the project |

A snapshot ends as `committed` (`0`), `restored` (`1`) or `incomplete` (`3`).
`post`, `recover` and `snapshot` end with one line on standard error, such as
`release outcome: restored v0.15.0 (status 1, gate status 2)`.

An ordinary build ends with the status of its gate when that is 0 to 3, and
with 1 for any other value. When the gate failed and `post` fails too, the
gate's status is kept and both causes are reported. When the gate passed and
`post` fails, the build ends with 1.

## What a release checks first

`pre rel` refuses, with status 2 and before any write, unless all of this holds:

- `main` is checked out, and no merge, rebase, cherry-pick, revert or bisect is
  in progress.
- No other release or snapshot of the project is pending.
- `version.txt` holds `X.Y.Z-SNAPSHOT -- <title>` and notes, no tag names
  `X.Y.Z` in either spelling, and `X.Y.Z` is higher than every validated release
  of `main`.
- The release tooling is clean, and not below the
  [project's minimum](automation-and-direct-invocation.md#minimum-tooling-version-of-a-project).
- The files the release writes are committed, and so is everything else, unless
  `.exempt-files` names it or `--allow-unrelated-dirty` accepts it. What is
  accepted keeps its place in the index and on disk, outside the release commit.
- The version sources agree, and the changelog can be rendered, or a curated one
  has its section.
- Git knows who commits, and a commit that must be signed can be. A setting that
  asks for signed tags is refused: the release tag is written unsigned.

`.exempt-files`, at the project root, holds one regular expression per line, each
searched so that it reaches the end of a path; an empty line and a line starting
with `#` do not count. It never covers a file the release writes.

A tooling below the minimum is given one chance: its tags are fetched once from
the remote of its `main`, then compared again. An ordinary build never fetches.

`pre rel` then writes the version and the changelog, commits exactly those
files on `main`, and creates the tag `vX.Y.Z` with the notes and a last line
such as `Release tooling: llm-shared v0.14.0-4-gabc1234`. Commit hooks do not
run for that commit. The tag counts as a release only once `[valid]` follows
that line, in this clone and in every other one. A tag made before this engine
has no such line, and counts as a validated release.

## Consuming build contract

A project that releases through the engine has a `build.bat` that follows these
rules in this order:

1. It checks its arguments as text, then runs itself again in a command
   processor of its own, and returns that processor's status at once.
2. In that processor, `setlocal` comes first, so that no variable of the build
   outlives it.
3. It takes the project root from `%~dp0` and calls the project's `senv.bat`
   once.
4. It finds llm-shared: `..\llm-shared` first, then `LLM_SHARED_DIR`. The same
   launcher runs `pre` and `post`.
5. It calls `pre` with the project root and all of its arguments.
6. A status other than 0 ends the build with that status. The gate does not run.
7. `release_snapshot_done` equal to `1` ends the build with status 0.
8. It runs the project's gate, and keeps its status in `build_status`. When
   `build_must_fail` is set, that status must not be 0.
9. It calls `post` with `build_status`, and ends with the status of `post`.

A complete example, which the tests run, is
`tests/unit/tools/release_workflow/lifecycle_consuming_project/build.bat`.

### Owner of one build

The engine accepts a gate result only from the build that prepared the release,
so each build needs a process that ends with it. This is what the first rule
gives. After the check of the arguments:

```bat
set "_release_owner_root=%~dp0"
set _release_owner_self="%~f0"
set "_release_owner_args=%*"
if not defined _release_owner_args set "_release_owner_args= "
"%SystemRoot%\System32\cmd.exe" /d /v:on /s /c "!_release_owner_self! !_release_owner_args!"
exit /b %ERRORLEVEL%
```

The first line of `build.bat` recognizes the second run, and the owner clears
the marker at once, so a `build.bat` started by the gate gets an owner of its
own:

```bat
if defined _release_owner_root if "%_release_owner_root%"=="%~dp0" goto release_owner
```

Keep `/d /v:on /s /c` as it is: `!` is read once, after the line was parsed, so
neither the path nor an argument is read a second time as batch text.

### Accepted build arguments

A build argument may hold spaces inside a pair of quotes. The characters `&`,
`|`, `<`, `>`, `^`, `%` and `!`, a quote left alone and a quote after a
backslash are refused with status 2, before anything runs.

The check reads the arguments as `cmd` echoes them. A command processor
started with `cmd /q` never echoes, so `build.bat` refuses every call from
it, even one without arguments. Call it from a processor started without `/q`.

### Relative call of the launcher

`call` doubles a caret of a quoted path, so the launcher is called from its own
folder, and the root travels in a variable:

```bat
pushd "%release_tooling%\bin"
call .\release_workflow.bat pre --project-root-env release_build_root %*
set "pre_status=%ERRORLEVEL%"
popd
```

### Variables given to the gate

A successful `pre` assigns all of these, empty when they do not apply:

| Variable | Value |
| --- | --- |
| `project_version` | `X.Y.Z` in a release, else the current version |
| `project_title` | the title of `version.txt` |
| `build_params` | the build arguments, each in quotes |
| `build_params_echos` | the same, for display |
| `build_must_fail` | `fail` after `prj_error` |
| `PRJ_REL_TITLE` | the title, in a release only |
| `release_snapshot_done` | `1` after `snap` |
| `release_non_interactive` | `1` when the build must not ask |
| `release_transaction`, `release_gate_token`, `release_handoff_id` | for `post`; the gate leaves them alone |

They come from a batch file `a.release-handoff.<id>.bat` in the project's
artifact home, `.reviews` by default. The launcher calls it after `pre`; when it
cannot be called completely, the launcher returns 1 and the gate does not run.

### Last failed tests in the release gate

The gate of a release builds the release, and runs again only the tests that
failed last: normally none, or one. The full suite ran before the release was
started, and the release changes a version and a changelog. With pytest that is
`--last-failed --lfnf=none`, whose status 5 means that there was nothing to run
again, so `build.bat` reads it as 0. The engine does not inspect the gate: this
rule belongs to the project's `build.bat`.

### Build without the tooling

When neither llm-shared folder exists, `build.bat` prints one warning naming
what is missing, then runs an ordinary build and ends with the gate's own
status. `rel`, `snap` and a word starting with `rel_title` are refused with a
status other than 0, wherever they stand among the arguments, since nothing can
undo a release there. The aliases need the launcher, so only a direct call of
`build.bat` reaches this branch.

## Next snapshot

`uver minor`, `b snap minor` and `snapshot minor` do the same work: they set the
version sources to the next snapshot and commit them with the subject
`chore(release): prepare for new 'X.Y.Z-SNAPSHOT'`. They create no tag, and run
on any branch.

`patch`, `minor` and `major` count from the highest validated release that
`HEAD` reaches, or from `0.0.0` when there is none. After `v0.14.0`, `minor`
gives `0.15.0-SNAPSHOT`, also from `0.14.1-SNAPSHOT`. The result must be higher
than the current version and than that release, and no tag may name it.

The title and the notes stay as they are, unless a console answer or an input
file replaces them: its first line is the title, the rest the notes. One line
alone replaces the title and keeps the notes. An empty title line is refused.

## Pending release

A release or a snapshot that stopped before its end is pending. Until it is
finished or recovered:

- an ordinary build still runs, with a warning that names it;
- another release, a snapshot, `versions set`, `changelog`, `fixes init` and
  `fixes convert` are refused with status 2;
- `cleanup` does not list its files.

`status` without an option shows the latest one. The message of an
`unvalidated` or `unresolved` release gives the two ways on:

| Command | Effect |
| --- | --- |
| `post --transaction <id> 0` | checks the release again and validates it when its commit, tag, files and tooling are the prepared ones; accepted only when the gate already gave that result |
| `recover`, or `crel` | undoes the release |

A gate that was interrupted never gave a result, so that release can only be
recovered.

## Recovery of a stopped release

`crel` takes no choice. It undoes what the pending release or snapshot wrote:
the unvalidated tag, the commit, the files and their index entries. It then
ends with status 1, `restored`. A release whose valid tag is already in place is
finished instead, with status 0. It never deletes a validated release, another
tag or a commit made later, and never runs a reset, a clean or a stash.

It refuses with status 2 while the build may still run, and names the process.
After Ctrl+C, answer the question of `cmd`, then type `crel` in the same window.

Every element is compared before anything changes. When one holds neither what
the release wrote nor what was there before, nothing is changed and the status
is 3. The report then gives, for each one, the value expected, the value found
and the command that brings it back. Do that, then type `crel` again.

### Lock without a readable record

When the record of a release is missing or unreadable, `crel` changes no file
of the project. In a console, it offers to remove the lock that the release
kept. Say yes only after checking yourself that no build of the project runs:
the lock alone does not prove it. Removing it restores nothing, and the files of
that release still block the next one.

### Manual reconciliation of a lost record

The files to settle all carry the identifier of the release, and the report
names each one:

- the directory `a.release-transaction.<id>`;
- each directory `a.version-transition.*` or `a.changelog-transition.*` whose
  `manifest.json` names that identifier;
- the file `a.release-handoff.<id>.bat`.

1. Copy all of them to another place, unchanged.
2. Compare the project's files with the `original.<n>` copies, and put back what
   is needed. The copies prove the files only. Check the index, `main`, the
   release tag and the commits against something else: the parent of the release
   commit, `git reflog main`, the message of the tag, or a backup.
3. With a backup of `record.json`, put it back in
   `a.release-transaction.<id>` and type `crel`: the normal recovery follows.
4. Run `status`. `pending_in_root` is `false` once nothing is pending. When
   something else is pending too, it stays `true`: check then that the reports
   of `crel` no longer name this identifier.

While any of it is uncertain, leave everything in place.

### Archive of a settled release

Without a backup of the record, a person ends the block by moving the files into
an archive, which the engine never reads. The engine itself never moves or
deletes them. Do it only when the project is completely reconciled:

1. Check that no build and no engine command of the project runs, and that no
   lock is kept.
2. List the artifact home's top level, each entry with its files, sizes and
   SHA-256.
3. Create a new directory `a.release-archive/<timestamp>-<id>` in the artifact
   home. Never reuse one.
4. Move the whole set named above into it: moving only an unreadable
   `record.json` leaves a directory without a record, which still blocks. Leave
   the evidence of any other identifier, and the evidence that names none, where
   it is.
5. List again: only that set left the top level, and it is unchanged in the
   archive.
6. Run `status`, as in the last step of the reconciliation.

## Outcome of one attempt

The status of `build.bat` does not say which release it speaks of. An
automation that must know draws a fresh identifier for each attempt, at least 16
random hexadecimal digits, then:

1. runs `status --invocation <id>`; `found` means the identifier is taken, so it
   draws another one, and `uncertain` stops the attempt;
2. runs
   `build.bat rel --non-interactive --invocation <id> --admission-file <path>`,
   where the path is a new `a.*` file of the artifact home;
3. runs `status --invocation <id>` again, and believes it only when the
   admission file holds the same transaction.

`pre` creates the admission file right after the release is recorded, and writes
the transaction's identifier into it. An attempt that was refused, or that lost
a race for its identifier, has none. The caller deletes the file.

`status` prints one JSON object:

```json
{"answer": "found", "invocation": "7f3a9c2e5b1d4e60",
 "transaction": "20261216T101502-8f3c2a91d04e7b65", "kind": "release",
 "version": "0.15.0", "tag": "v0.15.0", "state": "validated",
 "outcome": "validated", "status": 0, "gate_status": 0, "pending": false,
 "pending_in_root": false, "next": null,
 "recorded": "2026-12-16T10:17:44+01:00"}
```

| `answer` | Meaning |
| --- | --- |
| `found` | one record holds the identifier; `state`, `outcome` and `status` are its own |
| `uncertain` | no record that can be read holds it, but something of the project cannot be read, so nothing is ruled out |
| `none` | nothing holds it: the attempt was refused before its first write, or its record was deleted since |

`none` after a build that ended with 0 is a missing proof, not a success.
`pending_in_root` tells whether anything of the project is pending, whoever
started it.

## Engine files and their cleanup

A finished release keeps its record, its evidence and its handoff in the
artifact home. They block nothing, and the engine deletes them only after a yes:

- `build.bat rel` in a console offers to delete the files of the release it just
  validated;
- `build.bat rel --non-interactive` lists them and deletes nothing;
- an ordinary build prints one line with their number and size;
- `cleanup` lists every file it can delete, then asks.

Files of a pending release, or of a build that still runs, are not listed. Notes
and other `a.*` files are never listed.

An automation deletes in two calls, so that only what was shown is deleted:

| Call | Effect |
| --- | --- |
| `cleanup --listing <handle>` | prints the listing and remembers it under that handle |
| `cleanup --listing <handle> --accept` | deletes at most the files of that listing |
| `cleanup --listing <handle> --discard` | forgets the listing, deletes nothing |

A handle serves once in a checkout. A handle already used, an acceptance without
a listing and a second acceptance end with status 1 and delete nothing. After a
stop or a failure, make a new listing under a new handle.

Each file is read again just before it is deleted. When one changed, or a new
one appeared, the deletion of that release stops there and its record stays;
the other releases of the listing go on. The status is then 1, and a new listing
offers what remains.

### Registry of used handles

`a.release-cleanup.handles.json` in the artifact home remembers each used handle
with its time, one entry per listing. `cleanup` never lists it, and the engine
never shortens it. Deleting it by hand makes every old handle usable again: do
it only when no script can still send one. A listing nobody accepts stays as
`a.release-cleanup.<handle>.json` until `--discard`.

## Private tags of the tooling

When the release tooling and the project share one Git repository, as in
llm-shared's own release, the fetch of a tooling below the minimum does not touch
`refs/tags`. It uses `refs/release-workflow/tooling-tags/<pid>-<created>/`,
named after the process that fetched, and deletes those references before it
ends.

A process that was killed can leave them. Nothing reads them again; `status` and
the next fetch name them, and say whether that process still runs. The engine
never deletes them. Once the process is gone, list them and delete each one with
the object it was listed with:

```text
git for-each-ref --format="%(refname) %(objectname)" refs/release-workflow/tooling-tags/<pid>-<created>/
git update-ref -d <refname> <objectname>
```

Leave the references of any other `<pid>-<created>`: another release may be
using them.

Related: [Aliases and launchers](aliases-and-launchers.md),
[Automation and direct invocation](automation-and-direct-invocation.md),
[Version sources](version-sources.md) and
[Changelog management](changelog-management.md).
