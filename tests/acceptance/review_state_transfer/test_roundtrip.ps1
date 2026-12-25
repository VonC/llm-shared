$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$scriptPath = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..\..\tools\review_state_transfer.ps1'))
$fixture = Join-Path $env:TEMP ('upt-roundtrip-' + [guid]::NewGuid().ToString('N').Substring(0, 8))
$upt = Join-Path $fixture 'UPT\git'
$local = Join-Path $fixture 'local\git'
$repoUpt = Join-Path $upt 'UPT-review-state'
$repoLocal = Join-Path $local 'UPT-review-state'
$remote = Join-Path $fixture 'remote.git'
$projects = @('llm-shared', 'llm-shared_sibling_release_tooling', 'sample-project', 'sample-project_sentinel')
$env:GIT_AUTHOR_NAME = 'Review roundtrip fixture'
$env:GIT_AUTHOR_EMAIL = 'snapshot@example.invalid'
$env:GIT_COMMITTER_NAME = $env:GIT_AUTHOR_NAME
$env:GIT_COMMITTER_EMAIL = $env:GIT_AUTHOR_EMAIL

function Git([string[]]$Arguments) {
    & git.exe @Arguments
    if ($LASTEXITCODE -ne 0) { throw "Git fixture failure: $($Arguments -join ' ')" }
}
function Assert-SameBytes([string]$Left, [string]$Right) {
    $a = [Convert]::ToBase64String([IO.File]::ReadAllBytes($Left))
    $b = [Convert]::ToBase64String([IO.File]::ReadAllBytes($Right))
    if ($a -ne $b) { throw "Bytes differ: $Left and $Right" }
}
foreach ($project in $projects) {
    $folder = Join-Path $upt ($project + '\.reviews')
    New-Item -ItemType Directory -Path $folder -Force | Out-Null
    [IO.File]::WriteAllText((Join-Path $folder '.gitignore'), "*`n")
    [IO.File]::WriteAllText((Join-Path $folder 'note.md'), "UPT`nline`r`nmixed endings`n")
    [IO.File]::WriteAllText((Join-Path $folder 'delete-me.md'), 'original')
    New-Item -ItemType Directory -Path (Join-Path $local $project) -Force | Out-Null
    if ($project -ne 'sample-project_sentinel') {
        $folder = Join-Path $local ($project + '\.reviews')
        New-Item -ItemType Directory -Path $folder | Out-Null
        [IO.File]::WriteAllText((Join-Path $folder 'old-only.md'), 'before restore')
        [IO.File]::SetLastWriteTime((Join-Path $folder 'old-only.md'), [DateTime]'2026-12-09T23:59:59')
    }
}
$excluded = Join-Path $local 'llm-shared\.reviews\a.alm.keep'
$linkTarget = Join-Path $fixture 'outside'
New-Item -ItemType Directory -Path $excluded,$linkTarget -Force | Out-Null
[IO.File]::WriteAllText((Join-Path $linkTarget 'keep.txt'), 'untouched')
New-Item -ItemType Junction -Path (Join-Path $excluded 'assets') -Target $linkTarget | Out-Null
$publishedExcluded = Join-Path $local 'llm-shared\.reviews\usr8867-published-inspect'
New-Item -ItemType Directory -Path $publishedExcluded | Out-Null
New-Item -ItemType Junction -Path (Join-Path $publishedExcluded 'assets') -Target $linkTarget | Out-Null
$releaseExcluded = Join-Path $local 'llm-shared\.reviews\release-v1-preparation'
New-Item -ItemType Directory -Path $releaseExcluded | Out-Null
New-Item -ItemType Junction -Path (Join-Path $releaseExcluded 'assets') -Target $linkTarget | Out-Null
$pymupdfExcluded = Join-Path $local 'llm-shared\.reviews\pymupdf-render-lab'
New-Item -ItemType Directory -Path $pymupdfExcluded | Out-Null
New-Item -ItemType Junction -Path (Join-Path $pymupdfExcluded 'assets') -Target $linkTarget | Out-Null
$temporaryExcluded = Join-Path $local 'llm-shared\.reviews\a.tmp.keep'
New-Item -ItemType Directory -Path $temporaryExcluded | Out-Null
New-Item -ItemType Junction -Path (Join-Path $temporaryExcluded 'assets') -Target $linkTarget | Out-Null
$submoduleExcluded = Join-Path $local 'llm-shared\.reviews\a.submodule.keep'
New-Item -ItemType Directory -Path $submoduleExcluded | Out-Null
New-Item -ItemType Junction -Path (Join-Path $submoduleExcluded 'assets') -Target $linkTarget | Out-Null
$docsRefreshExcluded = Join-Path $local 'llm-shared\.reviews\a.docs-refresh.keep'
New-Item -ItemType Directory -Path $docsRefreshExcluded | Out-Null
New-Item -ItemType Junction -Path (Join-Path $docsRefreshExcluded 'assets') -Target $linkTarget | Out-Null
$presentationExcluded = Join-Path $local 'llm-shared\.reviews\presentation-alm-decklight'
New-Item -ItemType Directory -Path $presentationExcluded | Out-Null
New-Item -ItemType Junction -Path (Join-Path $presentationExcluded 'assets') -Target $linkTarget | Out-Null
$nestedPresentation = Join-Path $local 'llm-shared\.reviews\obsolete-parent\presentation-alm-decklight'
New-Item -ItemType Directory -Path $nestedPresentation -Force | Out-Null
New-Item -ItemType Junction -Path (Join-Path $nestedPresentation 'assets') -Target $linkTarget | Out-Null
[IO.File]::WriteAllText((Join-Path (Split-Path $nestedPresentation -Parent) 'obsolete.txt'), 'retain this local file')
$archiveNames = @('snapshot.tar', 'snapshot.tar.gz', 'snapshot.zip', 'snapshot.gz', 'snapshot.gzip')
$localArchiveParent = Join-Path $local 'llm-shared\.reviews\archive-parent'
New-Item -ItemType Directory -Path $localArchiveParent | Out-Null
foreach ($archiveName in $archiveNames) {
    [IO.File]::WriteAllText((Join-Path $upt ('llm-shared\.reviews\' + $archiveName)), 'UPT archive ' + $archiveName)
    [IO.File]::WriteAllText((Join-Path $localArchiveParent $archiveName.ToUpperInvariant()), 'local archive ' + $archiveName)
}
$archiveNamedDirectory = Join-Path $upt 'llm-shared\.reviews\ordinary.zip'
New-Item -ItemType Directory -Path $archiveNamedDirectory | Out-Null
[IO.File]::WriteAllText((Join-Path $archiveNamedDirectory 'keep.md'), 'directory remains included')
[IO.File]::WriteAllText((Join-Path $upt 'llm-shared\.reviews\keep.zip.md'), 'near match remains included')

# Test the PROG default on both PCs and the old SourceRoot alias in regressions.
$env:PROG = Split-Path $upt -Parent
& $scriptPath -Mode Snapshot -Bundle -OriginUrl $remote
if ((Git @('-C', $repoUpt, 'config', '--local', 'user.name')) -ne 'VonC') { throw 'New repository user.name is incorrect' }
if ((Git @('-C', $repoUpt, 'config', '--local', 'user.email')) -ne 'vonc@laposte.net') { throw 'New repository user.email is incorrect' }
if ((Git @('-C', $repoUpt, 'config', '--local', 'commit.gpgsign')) -ne 'false') { throw 'New repository signing is not disabled' }
Git @('clone', '--bare', $repoUpt, $remote)
if ((Git @('-C', $repoUpt, 'remote', 'get-url', 'origin')) -ne $remote) { throw 'Custom origin was not added' }
Git @('clone', '-c', 'core.autocrlf=true', $remote, $repoLocal)
$env:PROG = Split-Path $local -Parent
& $scriptPath -Mode Restore -DryRun
if (Test-Path -LiteralPath (Join-Path $repoLocal '.git\upt-review-transfers')) { throw 'Preview created backups' }
if ((Git @('-C', $repoLocal, 'config', 'core.autocrlf')) -ne 'true') { throw 'Preview modified configuration' }
if ((Git @('-C', $repoLocal, 'remote', 'get-url', 'origin')) -ne $remote) { throw 'Preview modified origin' }
if (-not (Test-Path -LiteralPath (Join-Path $local 'llm-shared\.reviews\old-only.md'))) { throw 'Preview changed target files' }
& $scriptPath -Mode Restore
if ((Git @('-C', $repoLocal, 'remote', 'get-url', 'origin')) -ne $remote) { throw 'Restore changed existing origin' }
foreach ($project in $projects) {
    foreach ($name in @('.gitignore', 'note.md', 'delete-me.md')) {
        Assert-SameBytes (Join-Path $upt ($project + '\.reviews\' + $name)) (Join-Path $local ($project + '\.reviews\' + $name))
    }
    if ($project -ne 'sample-project_sentinel' -and [IO.File]::ReadAllText((Join-Path $local ($project + '\.reviews\old-only.md'))) -ne 'before restore') { throw 'Restore removed a local file from before the cutoff' }
}
$transfers = @(Get-ChildItem -LiteralPath (Join-Path $repoLocal '.git\upt-review-transfers') -Directory)
if ($transfers.Count -ne 1) { throw 'Expected one backup' }
$backup = Join-Path $transfers[0].FullName 'before\llm-shared\.reviews\old-only.md'
if ([IO.File]::ReadAllText($backup) -ne 'before restore') { throw 'Restore backup is incomplete' }
foreach ($archiveName in $archiveNames) {
    if (Test-Path -LiteralPath (Join-Path $local ('llm-shared\.reviews\' + $archiveName))) { throw 'Source archive was restored' }
    if ([IO.File]::ReadAllText((Join-Path $localArchiveParent $archiveName)) -ne ('local archive ' + $archiveName)) { throw 'Restore changed a local archive' }
    if (Test-Path -LiteralPath (Join-Path $transfers[0].FullName ('before\llm-shared\.reviews\archive-parent\' + $archiveName))) { throw 'Backup copied an excluded archive' }
}
if ([IO.File]::ReadAllText((Join-Path $local 'llm-shared\.reviews\ordinary.zip\keep.md')) -ne 'directory remains included') { throw 'Archive-named directory was excluded' }
if ([IO.File]::ReadAllText((Join-Path $local 'llm-shared\.reviews\keep.zip.md')) -ne 'near match remains included') { throw 'Archive rule excluded a nearby name' }
if (-not (Test-Path -LiteralPath (Join-Path $excluded 'assets'))) { throw 'Excluded folder was removed' }
if (-not (Test-Path -LiteralPath (Join-Path $publishedExcluded 'assets'))) { throw 'Excluded published-inspect folder was removed' }
if (-not (Test-Path -LiteralPath (Join-Path $releaseExcluded 'assets'))) { throw 'Excluded preparation folder was removed' }
if (-not (Test-Path -LiteralPath (Join-Path $pymupdfExcluded 'assets'))) { throw 'Excluded pymupdf lab folder was removed' }
if (-not (Test-Path -LiteralPath (Join-Path $temporaryExcluded 'assets'))) { throw 'Excluded temporary folder was removed' }
if (-not (Test-Path -LiteralPath (Join-Path $submoduleExcluded 'assets'))) { throw 'Excluded submodule folder was removed' }
if (-not (Test-Path -LiteralPath (Join-Path $docsRefreshExcluded 'assets'))) { throw 'Excluded docs-refresh folder was removed' }
if (-not (Test-Path -LiteralPath (Join-Path $presentationExcluded 'assets'))) { throw 'Excluded presentation folder was removed' }
if (-not (Test-Path -LiteralPath (Join-Path $nestedPresentation 'assets'))) { throw 'Excluded presentation under an obsolete parent was removed' }
if ([IO.File]::ReadAllText((Join-Path (Split-Path $nestedPresentation -Parent) 'obsolete.txt')) -ne 'retain this local file') { throw 'Restore removed a local file absent from the snapshot' }
if ([IO.File]::ReadAllText((Join-Path $linkTarget 'keep.txt')) -ne 'untouched') { throw 'Junction target changed' }

# Work locally, snapshot, push to a private-remote stand-in, pull on UPT, restore.
$changed = Join-Path $local 'llm-shared\.reviews\note.md'
[IO.File]::WriteAllText($changed, "HOME changes`n")
Remove-Item -LiteralPath (Join-Path $local 'sample-project\.reviews\delete-me.md')
[IO.File]::WriteAllBytes((Join-Path $local 'sample-project_sentinel\.reviews\home-only.bin'), [byte[]](0, 255, 13, 10))
& $scriptPath -Mode Snapshot -Bundle
Git @('-C', $repoLocal, 'push', 'origin', 'main')
Git @('-C', $repoUpt, 'pull', '--ff-only', 'origin', 'main')
$env:PROG = Split-Path $upt -Parent
& $scriptPath -Mode Restore
foreach ($project in $projects) {
    Assert-SameBytes (Join-Path $upt ($project + '\.reviews\note.md')) (Join-Path $local ($project + '\.reviews\note.md'))
}
Assert-SameBytes (Join-Path $upt 'sample-project_sentinel\.reviews\home-only.bin') (Join-Path $local 'sample-project_sentinel\.reviews\home-only.bin')
if ([IO.File]::ReadAllText((Join-Path $upt 'sample-project\.reviews\delete-me.md')) -ne 'original') { throw 'Return restore propagated a deletion' }
if (@(Git @('-C', $repoUpt, 'status', '--porcelain')).Count) { throw 'UPT state repository is dirty' }
if (@(Git @('-C', $repoLocal, 'status', '--porcelain')).Count) { throw 'Local state repository is dirty' }
foreach ($archiveName in $archiveNames) {
    if ([IO.File]::ReadAllText((Join-Path $upt ('llm-shared\.reviews\' + $archiveName))) -ne ('UPT archive ' + $archiveName)) { throw 'Return restore changed an excluded archive' }
}

# A staged, uncommitted index must not be mistaken for the committed snapshot.
[IO.File]::WriteAllText((Join-Path $repoUpt 'llm-shared\.reviews\note.md'), 'not committed')
Git @('-C', $repoUpt, 'add', '--force', '--', 'llm-shared/.reviews/note.md')
$refused = $false
try { & $scriptPath -Mode Restore } catch { $refused = $true }
if (-not $refused) { throw 'Restore accepted an uncommitted index' }
if ([IO.File]::ReadAllText((Join-Path $upt 'llm-shared\.reviews\note.md')) -ne "HOME changes`n") { throw 'Refused restore changed target' }
Write-Host 'PASS: PROG defaults, clone adoption, exact-byte overlay restore despite CRLF checkout, missing target creation, backups, excluded links, full push/pull roundtrip, older/local files preserved, binary files and committed-index guard.'
Write-Host "Fixture: $fixture"
