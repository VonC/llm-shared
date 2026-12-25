$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$repoRoot = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..\..'))
$launcher = Join-Path $repoRoot 'bin\review_state_transfer.bat'
$fixture = Join-Path $env:TEMP ('review-state launcher-' + [guid]::NewGuid().ToString('N').Substring(0, 8))
$sourceBase = Join-Path $fixture 'projects'
$statePath = Join-Path $fixture 'state repo'
$env:GIT_AUTHOR_NAME = 'Launcher fixture'
$env:GIT_AUTHOR_EMAIL = 'fixture@example.invalid'
$env:GIT_COMMITTER_NAME = $env:GIT_AUTHOR_NAME
$env:GIT_COMMITTER_EMAIL = $env:GIT_AUTHOR_EMAIL
$env:LLM_SHARED_DIR = Join-Path $fixture 'stale-shared-path'
foreach ($project in @('alpha', 'beta')) {
    $reviews = Join-Path $sourceBase ($project + '\.reviews')
    New-Item -ItemType Directory -Path $reviews -Force | Out-Null
    [IO.File]::WriteAllText((Join-Path $reviews '.gitignore'), "*`n")
    [IO.File]::WriteAllText((Join-Path $reviews 'note [1].md'), $project)
    [IO.File]::SetLastWriteTime((Join-Path $reviews 'note [1].md'), [DateTime]'2026-12-11T12:00:00')
    New-Item -ItemType Directory -Path (Join-Path $reviews 'patched') | Out-Null
    [IO.File]::WriteAllText((Join-Path $reviews 'patched\ignored.md'), 'excluded')
}
Push-Location -LiteralPath $fixture
try {
    & $launcher -Mode Snapshot -ProjectsRoot $sourceBase -RepositoryRoot $statePath -Projects 'alpha;beta' -OriginUrl https://example.invalid/reviews.git -GitUserName 'Transfer Fixture' -GitUserEmail transfer@example.invalid -Bundle
    if ($LASTEXITCODE -ne 0) { throw 'Launcher failed for custom projects and paths with spaces' }
    foreach ($project in @('alpha', 'beta')) {
        if ([IO.File]::ReadAllText((Join-Path $statePath ($project + '\.reviews\note [1].md'))) -ne $project) { throw 'Custom project was not copied' }
        if (Test-Path -LiteralPath (Join-Path $statePath ($project + '\.reviews\patched'))) { throw 'Patched folder was copied' }
    }
    $name = & git.exe -C $statePath config --local user.name
    if ($LASTEXITCODE -ne 0 -or $name -ne 'Transfer Fixture') { throw 'Custom user.name was not configured' }
    $email = & git.exe -C $statePath config --local user.email
    if ($LASTEXITCODE -ne 0 -or $email -ne 'transfer@example.invalid') { throw 'Custom user.email was not configured' }
    $origin = & git.exe -C $statePath remote get-url origin
    if ($LASTEXITCODE -ne 0 -or $origin -ne 'https://example.invalid/reviews.git') { throw 'Custom origin was not configured' }
    $help = @(& $launcher '-Help')
    if ($LASTEXITCODE -ne 0 -or ($help -join "`n") -notmatch 'ModifiedSince') { throw 'Launcher help did not expose the transfer options' }
    foreach ($invalidProjects in @('alpha;ALPHA', '..\outside')) {
        $invalidState = Join-Path $fixture 'invalid-state'
        & $launcher -ProjectsRoot $sourceBase -RepositoryRoot $invalidState -Projects $invalidProjects -DryRun
        if ($LASTEXITCODE -eq 0 -or (Test-Path -LiteralPath $invalidState)) { throw 'Unsafe project selection was not rejected before changes' }
    }
} finally { Pop-Location }
Write-Host 'PASS: full-path launcher, spaces, stale shared environment, custom projects/origin/identity, patched exclusion, help and invalid-project rejection.'
Write-Host "Fixture: $fixture"
exit 0
