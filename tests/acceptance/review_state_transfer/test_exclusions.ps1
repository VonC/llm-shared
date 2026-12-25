$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$scriptPath = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..\..\tools\review_state_transfer.ps1'))
$fixture = Join-Path $env:TEMP ('upt-reviews-' + [guid]::NewGuid().ToString('N').Substring(0, 8))
$sourceBase = Join-Path $fixture 'source'
$destination = Join-Path $fixture 'snapshot'
$projects = @('llm-shared', 'llm-shared_sibling_release_tooling', 'sample-project', 'sample-project_sentinel')
$env:GIT_AUTHOR_NAME = 'Review snapshot fixture'
$env:GIT_AUTHOR_EMAIL = 'snapshot@example.invalid'
$env:GIT_COMMITTER_NAME = $env:GIT_AUTHOR_NAME
$env:GIT_COMMITTER_EMAIL = $env:GIT_AUTHOR_EMAIL
foreach ($project in $projects) {
    $folder = Join-Path $sourceBase ($project + '\.reviews')
    New-Item -ItemType Directory -Path $folder -Force | Out-Null
    [IO.File]::WriteAllText((Join-Path $folder '.gitignore'), "*`n")
    [IO.File]::WriteAllText((Join-Path $folder 'note.md'), 'keep')
}
$reviewRoot = Join-Path $sourceBase 'llm-shared\.reviews'
$linkTarget = Join-Path $fixture 'link-target'
New-Item -ItemType Directory -Path $linkTarget | Out-Null
[IO.File]::WriteAllText((Join-Path $linkTarget 'untouched.txt'), 'outside')
$candidate = Join-Path $reviewRoot 'a.alm.tmp.decklight-011\candidate'
New-Item -ItemType Directory -Path $candidate -Force | Out-Null
New-Item -ItemType Junction -Path (Join-Path $candidate 'assets') -Target $linkTarget | Out-Null
$nested = Join-Path $reviewRoot 'nested\a.alm.tmp.example\.git'
New-Item -ItemType Directory -Path $nested -Force | Out-Null
[IO.File]::WriteAllText((Join-Path $nested 'ignored.txt'), 'skip')
$uppercase = Join-Path $reviewRoot 'A.ALM.UPPER'
New-Item -ItemType Directory -Path $uppercase | Out-Null
[IO.File]::WriteAllText((Join-Path $uppercase 'ignored.txt'), 'skip')
New-Item -ItemType Junction -Path (Join-Path $reviewRoot 'a.alm-linked') -Target $linkTarget | Out-Null
[IO.File]::WriteAllText((Join-Path $reviewRoot 'a.alm.note.md'), 'file stays')
$published = Join-Path $reviewRoot 'usr8867-published-inspect\candidate'
New-Item -ItemType Directory -Path $published -Force | Out-Null
New-Item -ItemType Junction -Path (Join-Path $published 'assets') -Target $linkTarget | Out-Null
$publishedNested = Join-Path $reviewRoot 'nested\usr999-published-inspect\.git'
New-Item -ItemType Directory -Path $publishedNested -Force | Out-Null
[IO.File]::WriteAllText((Join-Path $publishedNested 'ignored.txt'), 'skip')
$publishedUpper = Join-Path $reviewRoot 'USRABC-PUBLISHED-INSPECT'
New-Item -ItemType Directory -Path $publishedUpper | Out-Null
[IO.File]::WriteAllText((Join-Path $publishedUpper 'ignored.txt'), 'skip')
New-Item -ItemType Junction -Path (Join-Path $reviewRoot 'usr-linked-published-inspect') -Target $linkTarget | Out-Null
foreach ($keptFolder in @('user8867-published-inspect', 'usr8867-published-inspect-extra', 'release-tooling-preparation-extra', 'pymupdf-render-lab-extra', 'a.tm-cache', 'a.submod-cache', 'a.docs-refres-cache')) {
    $keptPath = Join-Path $reviewRoot $keptFolder
    New-Item -ItemType Directory -Path $keptPath | Out-Null
    [IO.File]::WriteAllText((Join-Path $keptPath 'keep.md'), 'keep')
}
[IO.File]::WriteAllText((Join-Path $reviewRoot 'usr-file-published-inspect'), 'file stays')
$release = Join-Path $reviewRoot 'release-v1-preparation\candidate'
New-Item -ItemType Directory -Path $release -Force | Out-Null
New-Item -ItemType Junction -Path (Join-Path $release 'assets') -Target $linkTarget | Out-Null
$releaseNested = Join-Path $reviewRoot 'nested\release-v2-preparation\.git'
New-Item -ItemType Directory -Path $releaseNested -Force | Out-Null
[IO.File]::WriteAllText((Join-Path $releaseNested 'ignored.txt'), 'skip')
$releaseUpper = Join-Path $reviewRoot 'RELEASE-V3-PREPARATION'
New-Item -ItemType Directory -Path $releaseUpper | Out-Null
[IO.File]::WriteAllText((Join-Path $releaseUpper 'ignored.txt'), 'skip')
New-Item -ItemType Junction -Path (Join-Path $reviewRoot 'release-linked-preparation') -Target $linkTarget | Out-Null
[IO.File]::WriteAllText((Join-Path $reviewRoot 'release-file-preparation'), 'file stays')
$pymupdf = Join-Path $reviewRoot 'pymupdf-render-lab\candidate'
New-Item -ItemType Directory -Path $pymupdf -Force | Out-Null
New-Item -ItemType Junction -Path (Join-Path $pymupdf 'assets') -Target $linkTarget | Out-Null
$pymupdfNested = Join-Path $reviewRoot 'nested\pymupdf-text-lab\.git'
New-Item -ItemType Directory -Path $pymupdfNested -Force | Out-Null
[IO.File]::WriteAllText((Join-Path $pymupdfNested 'ignored.txt'), 'skip')
$pymupdfUpper = Join-Path $reviewRoot 'PYMUPDF-UPPER-LAB'
New-Item -ItemType Directory -Path $pymupdfUpper | Out-Null
[IO.File]::WriteAllText((Join-Path $pymupdfUpper 'ignored.txt'), 'skip')
New-Item -ItemType Junction -Path (Join-Path $reviewRoot 'pymupdf-linked-lab') -Target $linkTarget | Out-Null
[IO.File]::WriteAllText((Join-Path $reviewRoot 'pymupdf-file-lab'), 'file stays')
$temporary = Join-Path $reviewRoot 'a.tmp\candidate'
New-Item -ItemType Directory -Path $temporary -Force | Out-Null
New-Item -ItemType Junction -Path (Join-Path $temporary 'assets') -Target $linkTarget | Out-Null
$temporaryNested = Join-Path $reviewRoot 'nested\a.tmp-cache\.git'
New-Item -ItemType Directory -Path $temporaryNested -Force | Out-Null
[IO.File]::WriteAllText((Join-Path $temporaryNested 'ignored.txt'), 'skip')
$temporaryUpper = Join-Path $reviewRoot 'A.TMP.UPPER'
New-Item -ItemType Directory -Path $temporaryUpper | Out-Null
[IO.File]::WriteAllText((Join-Path $temporaryUpper 'ignored.txt'), 'skip')
New-Item -ItemType Junction -Path (Join-Path $reviewRoot 'a.tmp-linked') -Target $linkTarget | Out-Null
[IO.File]::WriteAllText((Join-Path $reviewRoot 'a.tmp.note.md'), 'file stays')
$submodule = Join-Path $reviewRoot 'a.submodule\candidate'
New-Item -ItemType Directory -Path $submodule -Force | Out-Null
New-Item -ItemType Junction -Path (Join-Path $submodule 'assets') -Target $linkTarget | Out-Null
$submoduleNested = Join-Path $reviewRoot 'nested\a.submodule-checkout\.git'
New-Item -ItemType Directory -Path $submoduleNested -Force | Out-Null
[IO.File]::WriteAllText((Join-Path $submoduleNested 'ignored.txt'), 'skip')
$submoduleUpper = Join-Path $reviewRoot 'A.SUBMODULE.UPPER'
New-Item -ItemType Directory -Path $submoduleUpper | Out-Null
[IO.File]::WriteAllText((Join-Path $submoduleUpper 'ignored.txt'), 'skip')
New-Item -ItemType Junction -Path (Join-Path $reviewRoot 'a.submodule-linked') -Target $linkTarget | Out-Null
[IO.File]::WriteAllText((Join-Path $reviewRoot 'a.submodule.note.md'), 'file stays')
$docsRefresh = Join-Path $reviewRoot 'a.docs-refresh\candidate'
New-Item -ItemType Directory -Path $docsRefresh -Force | Out-Null
New-Item -ItemType Junction -Path (Join-Path $docsRefresh 'assets') -Target $linkTarget | Out-Null
$docsRefreshNested = Join-Path $reviewRoot 'nested\a.docs-refresh-checkout\.git'
New-Item -ItemType Directory -Path $docsRefreshNested -Force | Out-Null
[IO.File]::WriteAllText((Join-Path $docsRefreshNested 'ignored.txt'), 'skip')
$docsRefreshUpper = Join-Path $reviewRoot 'A.DOCS-REFRESH.UPPER'
New-Item -ItemType Directory -Path $docsRefreshUpper | Out-Null
[IO.File]::WriteAllText((Join-Path $docsRefreshUpper 'ignored.txt'), 'skip')
New-Item -ItemType Junction -Path (Join-Path $reviewRoot 'a.docs-refresh-linked') -Target $linkTarget | Out-Null
[IO.File]::WriteAllText((Join-Path $reviewRoot 'a.docs-refresh.note.md'), 'file stays')
$presentation = Join-Path $reviewRoot 'presentation-alm-decklight\candidate'
New-Item -ItemType Directory -Path $presentation -Force | Out-Null
New-Item -ItemType Junction -Path (Join-Path $presentation 'assets') -Target $linkTarget | Out-Null
foreach ($relative in @('nested\presentation-alm-decklight\.git', 'uppercase\PRESENTATION-ALM-DECKLIGHT')) {
    $folder = Join-Path $reviewRoot $relative
    New-Item -ItemType Directory -Path $folder -Force | Out-Null
    [IO.File]::WriteAllText((Join-Path $folder 'ignored.txt'), 'skip')
}
New-Item -ItemType Directory -Path (Join-Path $reviewRoot 'links') | Out-Null
New-Item -ItemType Junction -Path (Join-Path $reviewRoot 'links\presentation-alm-decklight') -Target $linkTarget | Out-Null
New-Item -ItemType Directory -Path (Join-Path $reviewRoot 'presentation-alm-decklight-extra'),(Join-Path $reviewRoot 'files') | Out-Null
[IO.File]::WriteAllText((Join-Path $reviewRoot 'presentation-alm-decklight-extra\keep.md'), 'keep')
[IO.File]::WriteAllText((Join-Path $reviewRoot 'files\presentation-alm-decklight'), 'file stays')
$archiveNames = @('snapshot.tar', 'snapshot.tar.gz', 'snapshot.zip', 'snapshot.gz', 'snapshot.gzip')
foreach ($archiveName in $archiveNames) {
    [IO.File]::WriteAllText((Join-Path $reviewRoot $archiveName), 'source archive ' + $archiveName)
    [IO.File]::WriteAllText((Join-Path $reviewRoot ('nested\' + $archiveName.ToUpperInvariant())), 'nested archive ' + $archiveName)
}
& $scriptPath -SourceRoot $sourceBase -RepositoryRoot $destination -DryRun
if (Test-Path -LiteralPath $destination) { throw 'Preview mutated destination' }
# Simulate a first attempt that copied and staged the excluded presentation.
& git init --initial-branch=main $destination
if ($LASTEXITCODE -ne 0) { throw 'Unable to initialize the interrupted snapshot fixture' }
New-Item -ItemType Directory -Path (Join-Path $destination 'llm-shared\.reviews') -Force | Out-Null
$archiveBlobs = @{}
foreach ($archiveName in $archiveNames) {
    $archivePath = Join-Path $destination ('llm-shared\.reviews\' + $archiveName)
    [IO.File]::WriteAllText($archivePath, 'already staged archive ' + $archiveName)
    & git -C $destination add --force -- ('llm-shared/.reviews/' + $archiveName)
    if ($LASTEXITCODE -ne 0) { throw 'Unable to stage archive fixture' }
    $archiveBlobs[$archiveName] = & git -C $destination hash-object --no-filters $archivePath
    if ($LASTEXITCODE -ne 0) { throw 'Unable to identify archive fixture' }
}
$alreadyCopied = Join-Path $destination 'llm-shared\.reviews\presentation-alm-decklight'
New-Item -ItemType Directory -Path $alreadyCopied -Force | Out-Null
$alreadyCopiedFile = Join-Path $alreadyCopied 'ignored.txt'
[IO.File]::WriteAllText($alreadyCopiedFile, 'must not enter new bundle')
& git -C $destination add --force -- llm-shared/.reviews/presentation-alm-decklight/ignored.txt
if ($LASTEXITCODE -ne 0) { throw 'Unable to stage the interrupted snapshot fixture' }
$ignoredBlob = & git -C $destination hash-object --no-filters $alreadyCopiedFile
if ($LASTEXITCODE -ne 0) { throw 'Unable to identify the excluded blob' }
New-Item -ItemType Junction -Path (Join-Path $alreadyCopied 'assets') -Target $linkTarget | Out-Null
& $scriptPath -SourceRoot $sourceBase -RepositoryRoot $destination -Bundle
if ((& git -C $destination remote get-url origin) -ne 'https://github.com/VonC/UPT-review-state.git') { throw 'Default origin was not added' }
$paths = @(& git -C $destination ls-files)
if ($LASTEXITCODE -ne 0 -or $paths.Count -ne 24) { throw "Expected 24 included files, got $($paths.Count)" }
foreach ($archiveName in $archiveNames) {
    if ($paths -contains ('llm-shared/.reviews/' + $archiveName)) { throw "Archive is still staged: $archiveName" }
    if (Test-Path -LiteralPath (Join-Path $destination ('llm-shared\.reviews\nested\' + $archiveName))) { throw "Nested archive was copied: $archiveName" }
    if ([IO.File]::ReadAllText((Join-Path $destination ('llm-shared\.reviews\' + $archiveName))) -ne ('already staged archive ' + $archiveName)) { throw "Already copied archive was changed: $archiveName" }
}
foreach ($keptFile in @('presentation-alm-decklight-extra/keep.md', 'files/presentation-alm-decklight')) {
    if ($paths -notcontains ('llm-shared/.reviews/' + $keptFile)) { throw "Presentation rule was too broad: $keptFile" }
}
if ($paths -contains 'llm-shared/.reviews/presentation-alm-decklight/ignored.txt') { throw 'Previously staged presentation is still tracked' }
if (-not (Test-Path -LiteralPath $alreadyCopiedFile)) { throw 'Already copied presentation was deleted from disk' }
$bundleClone = Join-Path $fixture 'bundle-check'
& git clone ($destination + '.bundle') $bundleClone
if ($LASTEXITCODE -ne 0) { throw 'Unable to clone generated bundle' }
foreach ($archiveName in $archiveNames) {
    $archiveHash = $archiveBlobs[$archiveName]
    $archiveBlobResult = $archiveHash | & git -C $bundleClone cat-file --batch-check
    if ($LASTEXITCODE -ne 0 -or $archiveBlobResult -ne ($archiveHash + ' missing')) { throw "Staged archive entered the bundle: $archiveName" }
}
$blobResult = $ignoredBlob | & git -C $bundleClone cat-file --batch-check
if ($LASTEXITCODE -ne 0 -or $blobResult -ne ($ignoredBlob + ' missing')) { throw 'Excluded staged bytes leaked into the bundle' }
if ($paths -notcontains 'llm-shared/.reviews/a.alm.note.md') { throw 'The rule incorrectly excluded a file' }
foreach ($keptFile in @('user8867-published-inspect/keep.md', 'usr8867-published-inspect-extra/keep.md', 'usr-file-published-inspect', 'release-tooling-preparation-extra/keep.md', 'release-file-preparation', 'pymupdf-render-lab-extra/keep.md', 'pymupdf-file-lab', 'a.tm-cache/keep.md', 'a.tmp.note.md', 'a.submod-cache/keep.md', 'a.submodule.note.md', 'a.docs-refres-cache/keep.md', 'a.docs-refresh.note.md')) {
    if ($paths -notcontains ('llm-shared/.reviews/' + $keptFile)) { throw "Rule was too broad: $keptFile" }
}
if (@(Get-ChildItem -LiteralPath $destination -Recurse -Force | Where-Object { $_.PSIsContainer -and $_.FullName -ne $alreadyCopied -and ($_.Name -like 'a.alm*' -or $_.Name -like 'a.tmp*' -or $_.Name -like 'a.submodule*' -or $_.Name -like 'a.docs-refresh*' -or $_.Name -like 'usr*-published-inspect' -or $_.Name -like 'release-*-preparation' -or $_.Name -like 'pymupdf-*-lab' -or $_.Name -eq 'presentation-alm-decklight') }).Count) {
    throw 'Excluded folders were copied'
}
# An older snapshot may already have tracked content which now needs exclusion.
$oldFolder = Join-Path $destination 'llm-shared\.reviews\A.ALM.OLD'
New-Item -ItemType Directory -Path $oldFolder | Out-Null
[IO.File]::WriteAllText((Join-Path $oldFolder 'old.txt'), 'old snapshot')
$oldPublished = Join-Path $destination 'llm-shared\.reviews\USR8867-PUBLISHED-INSPECT'
New-Item -ItemType Directory -Path $oldPublished | Out-Null
[IO.File]::WriteAllText((Join-Path $oldPublished 'old.txt'), 'old snapshot')
$oldRelease = Join-Path $destination 'llm-shared\.reviews\RELEASE-OLD-PREPARATION'
New-Item -ItemType Directory -Path $oldRelease | Out-Null
[IO.File]::WriteAllText((Join-Path $oldRelease 'old.txt'), 'old snapshot')
$oldPymupdf = Join-Path $destination 'llm-shared\.reviews\PYMUPDF-OLD-LAB'
New-Item -ItemType Directory -Path $oldPymupdf | Out-Null
[IO.File]::WriteAllText((Join-Path $oldPymupdf 'old.txt'), 'old snapshot')
$oldTemporary = Join-Path $destination 'llm-shared\.reviews\A.TMP.OLD'
New-Item -ItemType Directory -Path $oldTemporary | Out-Null
[IO.File]::WriteAllText((Join-Path $oldTemporary 'old.txt'), 'old snapshot')
$oldSubmodule = Join-Path $destination 'llm-shared\.reviews\A.SUBMODULE.OLD'
New-Item -ItemType Directory -Path $oldSubmodule | Out-Null
[IO.File]::WriteAllText((Join-Path $oldSubmodule 'old.txt'), 'old snapshot')
$oldDocsRefresh = Join-Path $destination 'llm-shared\.reviews\A.DOCS-REFRESH.OLD'
New-Item -ItemType Directory -Path $oldDocsRefresh | Out-Null
[IO.File]::WriteAllText((Join-Path $oldDocsRefresh 'old.txt'), 'old snapshot')
$oldPresentation = Join-Path $destination 'llm-shared\.reviews\old\presentation-alm-decklight'
New-Item -ItemType Directory -Path $oldPresentation -Force | Out-Null
[IO.File]::WriteAllText((Join-Path $oldPresentation 'old.txt'), 'old snapshot')
& git -C $destination add --force -- llm-shared/.reviews/old/presentation-alm-decklight/old.txt
if ($LASTEXITCODE -ne 0) { throw 'Unable to construct the old presentation snapshot' }
$oldArchivePath = Join-Path $destination 'llm-shared\.reviews\old\PREVIOUS.TAR'
[IO.File]::WriteAllText($oldArchivePath, 'old committed archive')
& git -C $destination add --force -- llm-shared/.reviews/old/PREVIOUS.TAR
if ($LASTEXITCODE -ne 0) { throw 'Unable to stage old committed archive' }
& git -C $destination add --force -- llm-shared/.reviews/A.ALM.OLD/old.txt llm-shared/.reviews/USR8867-PUBLISHED-INSPECT/old.txt llm-shared/.reviews/RELEASE-OLD-PREPARATION/old.txt llm-shared/.reviews/PYMUPDF-OLD-LAB/old.txt llm-shared/.reviews/A.TMP.OLD/old.txt llm-shared/.reviews/A.SUBMODULE.OLD/old.txt llm-shared/.reviews/A.DOCS-REFRESH.OLD/old.txt
if ($LASTEXITCODE -ne 0) { throw 'Unable to construct the old snapshot' }
& git -C $destination commit -m 'fixture: old excluded folder'
if ($LASTEXITCODE -ne 0) { throw 'Unable to commit the old snapshot' }
New-Item -ItemType Junction -Path (Join-Path $oldFolder 'assets') -Target $linkTarget | Out-Null
New-Item -ItemType Junction -Path (Join-Path $oldPublished 'assets') -Target $linkTarget | Out-Null
New-Item -ItemType Junction -Path (Join-Path $oldRelease 'assets') -Target $linkTarget | Out-Null
New-Item -ItemType Junction -Path (Join-Path $oldPymupdf 'assets') -Target $linkTarget | Out-Null
New-Item -ItemType Junction -Path (Join-Path $oldTemporary 'assets') -Target $linkTarget | Out-Null
New-Item -ItemType Junction -Path (Join-Path $oldSubmodule 'assets') -Target $linkTarget | Out-Null
New-Item -ItemType Junction -Path (Join-Path $oldDocsRefresh 'assets') -Target $linkTarget | Out-Null
New-Item -ItemType Junction -Path (Join-Path $oldPresentation 'assets') -Target $linkTarget | Out-Null
& $scriptPath -SourceRoot $sourceBase -RepositoryRoot $destination
$paths = @(& git -C $destination ls-files)
if ($LASTEXITCODE -ne 0 -or $paths.Count -ne 24) { throw 'An excluded folder is still tracked' }
if ([IO.File]::ReadAllText($oldArchivePath) -ne 'old committed archive') { throw 'Old committed archive was removed from disk' }
if (-not (Test-Path -LiteralPath (Join-Path $oldPresentation 'old.txt'))) { throw 'Old presentation files were deleted from disk' }
if (-not (Test-Path -LiteralPath (Join-Path $oldFolder 'old.txt'))) { throw 'Old excluded files were deleted from disk' }
if (-not (Test-Path -LiteralPath (Join-Path $oldPublished 'old.txt'))) { throw 'Old published-inspect files were deleted from disk' }
if (-not (Test-Path -LiteralPath (Join-Path $oldRelease 'old.txt'))) { throw 'Old preparation files were deleted from disk' }
if (-not (Test-Path -LiteralPath (Join-Path $oldPymupdf 'old.txt'))) { throw 'Old pymupdf lab files were deleted from disk' }
if (-not (Test-Path -LiteralPath (Join-Path $oldTemporary 'old.txt'))) { throw 'Old temporary files were deleted from disk' }
if (-not (Test-Path -LiteralPath (Join-Path $oldSubmodule 'old.txt'))) { throw 'Old submodule files were deleted from disk' }
if (-not (Test-Path -LiteralPath (Join-Path $oldDocsRefresh 'old.txt'))) { throw 'Old docs-refresh files were deleted from disk' }
$status = @(& git -C $destination status --porcelain)
if ($LASTEXITCODE -ne 0 -or $status.Count) { throw 'Excluded leftovers leave the snapshot dirty' }
& $scriptPath -SourceRoot $sourceBase -RepositoryRoot $destination
if ((& git -C $destination rev-list --count HEAD) -ne '3') { throw 'Repeat snapshot should not commit' }
if ([IO.File]::ReadAllText((Join-Path $linkTarget 'untouched.txt')) -ne 'outside') { throw 'External link target was changed' }
if (-not (Test-Path -LiteralPath (Join-Path $candidate 'assets'))) { throw 'Source junction was changed' }
# Recover a populated snapshot after its original .git directory is removed.
$retiredGit = Join-Path $fixture 'retired-git'
if (-not ([IO.Path]::GetFullPath($retiredGit).StartsWith([IO.Path]::GetFullPath($fixture) + '\'))) { throw 'Fixture move escaped the test root' }
Move-Item -LiteralPath (Join-Path $destination '.git') -Destination $retiredGit
& $scriptPath -SourceRoot $sourceBase -RepositoryRoot $destination -DryRun
if (Test-Path -LiteralPath (Join-Path $destination '.git')) { throw 'Recovery preview created a repository' }
& $scriptPath -SourceRoot $sourceBase -RepositoryRoot $destination -Bundle
if ((& git -C $destination config --local user.name) -ne 'VonC') { throw 'Recovery user.name is incorrect' }
if ((& git -C $destination config --local user.email) -ne 'vonc@laposte.net') { throw 'Recovery user.email is incorrect' }
if ((& git -C $destination config --local commit.gpgsign) -ne 'false') { throw 'Recovery signing is not disabled' }
$recoveredPaths = @(& git -C $destination ls-files)
if ($LASTEXITCODE -ne 0 -or $recoveredPaths.Count -ne 24) { throw 'Recovery did not preserve included review files' }
if ((& git -C $destination remote get-url origin) -ne 'https://github.com/VonC/UPT-review-state.git') { throw 'Recovery origin was not added' }
if (@(& git -C $destination status --porcelain).Count) { throw 'Recovered snapshot is dirty' }
[IO.File]::WriteAllText((Join-Path $destination 'unexpected.txt'), 'must reject')
$refused = $false
try { & $scriptPath -SourceRoot $sourceBase -RepositoryRoot $destination -DryRun } catch { $refused = $true }
if (-not $refused) { throw 'Unexpected snapshot root content was accepted' }
Write-Host 'PASS: all eight folder exclusions, root/nested/case variations and links, precise file matching, already copied/staged presentation absent from generated bundle, old tracked exclusions, source preservation and repeat run.'
Write-Host 'PASS: populated snapshot recovery after .git removal, local identity/signing configuration, origin setup and unexpected-content rejection.'
Write-Host 'PASS: archive exclusions at root/nested levels and uppercase names; already copied/staged archives preserved but absent from the bundle; previously committed archives untracked.'
Write-Host "Fixture: $fixture"
