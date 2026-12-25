$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$scriptPath = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..\..\tools\review_state_transfer.ps1'))
$fixture = Join-Path $env:TEMP ('upt-dates-' + [guid]::NewGuid().ToString('N').Substring(0, 8))
$sourceBase = Join-Path $fixture 'source'
$targetBase = Join-Path $fixture 'target'
$repository = Join-Path $fixture 'snapshot'
$projects = @('llm-shared', 'llm-shared_sibling_release_tooling', 'sample-project', 'sample-project_sentinel')
$env:GIT_AUTHOR_NAME = 'Review date fixture'
$env:GIT_AUTHOR_EMAIL = 'snapshot@example.invalid'
$env:GIT_COMMITTER_NAME = $env:GIT_AUTHOR_NAME
$env:GIT_COMMITTER_EMAIL = $env:GIT_AUTHOR_EMAIL
$oldDate = [DateTime]'2026-12-09T23:59:59'
$cutoff = [DateTime]'2026-12-10T00:00:00'
function Git([string[]]$Arguments) {
    & git.exe @Arguments
    if ($LASTEXITCODE -ne 0) { throw "Git fixture failure: $($Arguments -join ' ')" }
}
foreach ($project in $projects) {
    foreach ($root in @($sourceBase, $targetBase)) {
        New-Item -ItemType Directory -Path (Join-Path $root ($project + '\.reviews')) -Force | Out-Null
    }
    $oldSource = Join-Path $sourceBase ($project + '\.reviews\old.md')
    [IO.File]::WriteAllText($oldSource, 'old source')
    [IO.File]::SetLastWriteTime($oldSource, $oldDate)
    $oldTarget = Join-Path $targetBase ($project + '\.reviews\local-before-cutoff.md')
    [IO.File]::WriteAllText($oldTarget, 'old target stays')
    [IO.File]::SetLastWriteTime($oldTarget, $oldDate)
    [IO.File]::WriteAllText((Join-Path $targetBase ($project + '\.reviews\recent-local-only.md')), 'recent target stays')
}
$reviewRoot = Join-Path $sourceBase 'llm-shared\.reviews'
$unicodeName = 'caf' + [char]0xE9 + '.md'
$selected = @('boundary.md', 'latest.md', 'literal[1].md', $unicodeName, 'old-parent/new.md')
foreach ($name in $selected) {
    $path = Join-Path $reviewRoot $name
    New-Item -ItemType Directory -Path (Split-Path $path -Parent) -Force | Out-Null
    [IO.File]::WriteAllText($path, 'selected ' + $name)
    [IO.File]::SetLastWriteTime($path, [DateTime]'2026-12-11T12:00:00')
}
[IO.File]::SetLastWriteTime((Join-Path $reviewRoot 'boundary.md'), $cutoff)
[IO.File]::SetLastWriteTime((Join-Path $reviewRoot 'latest.md'), [DateTime]'2027-01-01T00:00:00')
[IO.Directory]::SetLastWriteTime((Join-Path $reviewRoot 'old-parent'), [DateTime]'2000-01-01')
[IO.File]::WriteAllText((Join-Path $reviewRoot 'recent.zip'), 'archive stays excluded')
New-Item -ItemType Directory -Path (Join-Path $reviewRoot 'patched') | Out-Null
[IO.File]::WriteAllText((Join-Path $reviewRoot 'patched\recent.md'), 'patched stays excluded')
$beforeOverwrite = Join-Path $targetBase 'llm-shared\.reviews\boundary.md'
[IO.File]::WriteAllText($beforeOverwrite, 'old version to back up')
[IO.File]::SetLastWriteTime($beforeOverwrite, $oldDate)

& $scriptPath -ProjectsRoot $sourceBase -RepositoryRoot $repository -DryRun
if (Test-Path -LiteralPath $repository) { throw 'Date-selection preview created a repository' }
Git @('init', '--initial-branch=main', $repository)
foreach ($project in $projects) {
    $folder = Join-Path $repository ($project + '\.reviews')
    New-Item -ItemType Directory -Path $folder -Force | Out-Null
    [IO.File]::WriteAllText((Join-Path $folder 'old.md'), 'already copied old bytes')
    [IO.File]::SetLastWriteTime((Join-Path $folder 'old.md'), $oldDate)
}
Git @('-C', $repository, 'add', '--force', '--all', '--', '.')
$oldBlob = Git @('-C', $repository, 'hash-object', '--no-filters', (Join-Path $repository 'llm-shared\.reviews\old.md'))
# A broad add or copy trying to read these old files would fail, not hang.
$lockedSource = [IO.File]::Open((Join-Path $reviewRoot 'old.md'), [IO.FileMode]::Open, [IO.FileAccess]::ReadWrite, [IO.FileShare]::None)
$lockedCopy = [IO.File]::Open((Join-Path $repository 'llm-shared\.reviews\old.md'), [IO.FileMode]::Open, [IO.FileAccess]::ReadWrite, [IO.FileShare]::None)
try { & $scriptPath -ProjectsRoot $sourceBase -RepositoryRoot $repository -Bundle }
finally { $lockedSource.Dispose(); $lockedCopy.Dispose() }
$trackedText = [string]::Join("`n", @(Git @('-C', $repository, 'ls-files', '-z')))
$tracked = @($trackedText -split "`0" | Where-Object { $_ })
if ($tracked.Count -ne $selected.Count) { throw "Wrong date selection: $($tracked.Count) paths" }
foreach ($name in $selected) { Git @('-C', $repository, 'cat-file', '-e', ('HEAD:llm-shared/.reviews/' + $name)) }
foreach ($project in $projects) {
    if ([IO.File]::ReadAllText((Join-Path $repository ($project + '\.reviews\old.md'))) -ne 'already copied old bytes') { throw 'Old copied bytes changed' }
}
if (@(Git @('-C', $repository, 'status', '--porcelain')).Count) { throw 'Unselected old files are not ignored' }
$bundleClone = Join-Path $fixture 'bundle-clone'
Git @('clone', ($repository + '.bundle'), $bundleClone)
$oldBlobResult = $oldBlob | & git.exe -C $bundleClone cat-file --batch-check
if ($LASTEXITCODE -ne 0 -or $oldBlobResult -ne ($oldBlob + ' missing')) { throw 'Old staged bytes entered the bundle' }
& $scriptPath -Mode Restore -ProjectsRoot $targetBase -RepositoryRoot $bundleClone
foreach ($name in $selected) {
    if ([IO.File]::ReadAllText((Join-Path $targetBase ('llm-shared\.reviews\' + $name))) -ne ('selected ' + $name)) { throw "Selected bytes not restored: $name" }
}
foreach ($project in $projects) {
    $folder = Join-Path $targetBase ($project + '\.reviews')
    if ([IO.File]::ReadAllText((Join-Path $folder 'local-before-cutoff.md')) -ne 'old target stays') { throw 'Restore deleted an old local file' }
    if ([IO.File]::GetLastWriteTime((Join-Path $folder 'local-before-cutoff.md')) -ne $oldDate) { throw 'Restore changed an old local timestamp' }
    if ([IO.File]::ReadAllText((Join-Path $folder 'recent-local-only.md')) -ne 'recent target stays') { throw 'Restore deleted a recent local file' }
    if (Test-Path -LiteralPath (Join-Path $folder 'old.md')) { throw 'Old source file was restored' }
}
$transfers = @(Get-ChildItem -LiteralPath (Join-Path $bundleClone '.git\upt-review-transfers') -Directory)
if ([IO.File]::ReadAllText((Join-Path $transfers[0].FullName 'before\llm-shared\.reviews\boundary.md')) -ne 'old version to back up') { throw 'Old overwritten file was not backed up' }
$firstHead = Git @('-C', $repository, 'rev-parse', 'HEAD')
& $scriptPath -ProjectsRoot $sourceBase -RepositoryRoot $repository
if ((Git @('-C', $repository, 'rev-parse', 'HEAD')) -ne $firstHead) { throw 'Repeat selected snapshot created another commit' }

# Date filtering must also remove previously committed files from the index.
[IO.File]::SetLastWriteTime((Join-Path $reviewRoot $unicodeName), $oldDate)
$originalConsoleEncoding = [Console]::OutputEncoding
try {
    [Console]::OutputEncoding = [Text.Encoding]::GetEncoding(1252)
    & $scriptPath -ProjectsRoot $sourceBase -RepositoryRoot $repository
    if ([Console]::OutputEncoding.CodePage -ne 1252) { throw 'Snapshot changed the original console encoding' }
} finally { [Console]::OutputEncoding = $originalConsoleEncoding }
$trackedText = [string]::Join("`n", @(Git @('-C', $repository, 'ls-files', '-z')))
if (@($trackedText -split "`0" | Where-Object { $_ }).Count -ne 4) { throw 'Previously tracked old file was not untracked' }
if (-not (Test-Path -LiteralPath (Join-Path $repository ('llm-shared\.reviews\' + $unicodeName)))) { throw 'Untracking removed a local file' }

# No eligible files is valid, including on the very first snapshot.
$emptyRepository = Join-Path $fixture 'empty-snapshot'
& $scriptPath -ProjectsRoot $sourceBase -RepositoryRoot $emptyRepository -ModifiedSince 2100-01-01 -Bundle
Git @('-C', $emptyRepository, 'rev-parse', '--verify', 'HEAD') | Out-Null
if (@(Git @('-C', $emptyRepository, 'ls-files')).Count) { throw 'Empty selection has tracked files' }
& $scriptPath -Mode Restore -ProjectsRoot $targetBase -RepositoryRoot $emptyRepository
if ([IO.File]::ReadAllText((Join-Path $targetBase 'llm-shared\.reviews\boundary.md')) -ne 'selected boundary.md') { throw 'Empty overlay removed a local file' }
$invalidRepository = Join-Path $fixture 'invalid-date'
$refused = $false
try { & $scriptPath -ProjectsRoot $sourceBase -RepositoryRoot $invalidRepository -ModifiedSince 2026-02-30 } catch { $refused = $true }
if (-not $refused -or (Test-Path -LiteralPath $invalidRepository)) { throw 'Invalid date was not rejected before changes' }
Write-Host 'PASS: inclusive local Dec 10 boundary, no upper limit, old parent traversal, literal/Unicode filenames, locked old files not read, exact staging, old staged content absent from bundle, old tracked files untracked, empty project/empty snapshot, overlay preservation and backups, invalid-date guard.'
Write-Host "Fixture: $fixture"
