<#
.SYNOPSIS
Transfers development checkouts' .reviews folders in either direction.
.DESCRIPTION
Snapshot copies local review state into a dedicated Git repository and commits
changes. Restore copies its committed snapshot into the local checkouts, after
backing up their existing review state. Run with agents and review jobs stopped.
Snapshot selects files last modified on or after December 10, 2026, inclusive
(local LastWriteTime, midnight). Override with -ModifiedSince yyyy-MM-dd.
There is no upper date limit. Git stages an explicit list of selected files;
older copied files are untracked and left on disk. Existing exclusions apply.
Timestamped phases and Git timings identify slow operations. Staging prints
each added file; only selected file content needs to be read and hashed.

Both computers default to their own %PROG%\git. Pull or transfer the review-state
repository between computers yourself. The script adds origin pointing to
https://github.com/VonC/UPT-review-state.git when origin is absent; override
that URL with -OriginUrl. An existing origin is preserved. It never creates a
GitHub repository, pulls, or pushes. Keep that repository private.
By default, new local repositories set user.name=VonC, user.email=vonc@laposte.net, and
commit.gpgsign=false. A populated snapshot folder whose .git was removed can
be reinitialized after validation of its four review trees.
The defaults retain the tested four-checkout UPT profile. Use -Projects with
semicolon-separated checkout folder names and -GitUserName/-GitUserEmail to
adapt it to another workspace. These identity options apply to new repositories.
Excluded folder names/patterns:
  a.alm*, a.tmp*, a.submodule*, a.docs-refresh*, usr*-published-inspect,
  release-*-preparation, pymupdf-*-lab, presentation-alm-decklight,
  docs-publication, redered, patched
These are skipped at every depth, without traversing them. Already-copied
excluded folders are untracked and skipped; their on-disk files are preserved.
Archive files matching *.tar, *.tar.gz, *.zip, *.gz, or *.gzip are also skipped
at every depth and untracked if already copied or staged. Local files remain.
Files committed in older snapshots remain in the full-history bundle.
Source project files are never staged.

Git content conversions are disabled to retain exact artifact bytes. Embedded
checkout paths are preserved, not rewritten. If absolute paths differ between
computers, review-resume can require separate relocation handling.
.EXAMPLE
powershell -NoProfile -ExecutionPolicy Bypass -File .\review_state_transfer.ps1 -Mode Snapshot -Bundle
.EXAMPLE
powershell -NoProfile -ExecutionPolicy Bypass -File .\review_state_transfer.ps1 -Mode Snapshot -ModifiedSince 2026-12-10 -Bundle
.EXAMPLE
powershell -NoProfile -ExecutionPolicy Bypass -File .\review_state_transfer.ps1 -Mode Restore
.EXAMPLE
powershell -NoProfile -ExecutionPolicy Bypass -File .\review_state_transfer.ps1 -Mode Restore -DryRun
.EXAMPLE
powershell -NoProfile -ExecutionPolicy Bypass -File .\review_state_transfer.ps1 -ProjectsRoot D:\prog\git -RepositoryRoot D:\Transfer\UPT-review-state
.EXAMPLE
Run these from CMD to send local review state to a configured private origin:
powershell -NoProfile -ExecutionPolicy Bypass -File .\review_state_transfer.ps1 -Mode Snapshot
git -C "%PROG%\git\UPT-review-state" push -u origin main

On the other computer, receive and apply that state:
git -C "%PROG%\git\UPT-review-state" pull --ff-only
powershell -NoProfile -ExecutionPolicy Bypass -File .\review_state_transfer.ps1 -Mode Restore
.NOTES
Defaults: projects under %PROG%\git; state repository UPT-review-state beside
them. -SourceRoot remains an alias for -ProjectsRoot. -Bundle creates a full
<repository-root>.bundle after Snapshot. Each snapshot versions exactly the
selected source files.

Restore accepts a normal Git clone and copies the committed selection as an
overlay: new or changed files are copied, and no local files are deleted.
Files absent from the snapshot, including files before December 10, remain.
A checkout with no selected files is valid. The date cutoff applies only to
Snapshot, not to checkout timestamps during Restore. Before changing any
checkout it backs up all existing included review files under
.git/upt-review-transfers/<id>/before.
The matching incoming directory holds the exact committed restore input.

Only <checkout>/.reviews/** is versioned. Management files and restore backups
stay inside .git. Ignored review files are force-added. Agent conversation
databases and uncommitted project files outside .reviews are not transferred.
#>
[CmdletBinding()]
param(
    [ValidateSet('Snapshot', 'Restore')]
    [string]$Mode = 'Snapshot',
    [Alias('SourceRoot')]
    [string]$ProjectsRoot,
    [string]$RepositoryRoot,
    [string]$OriginUrl = 'https://github.com/VonC/UPT-review-state.git',
    [string[]]$Projects = @('llm-shared', 'llm-shared_sibling_release_tooling', 'sample-project', 'sample-project_sentinel'),
    [string]$GitUserName = 'VonC',
    [string]$GitUserEmail = 'vonc@laposte.net',
    [string]$ModifiedSince = '2026-12-10',
    [switch]$Bundle,
    [switch]$DryRun,
    [switch]$Help
)

$PSModuleAutoloadingPreference = 'None'
Import-Module Microsoft.PowerShell.Management
Import-Module Microsoft.PowerShell.Utility
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest

if ($Help) {
    Get-Help -Name $PSCommandPath -Full | Out-String -Width 120 | Write-Output
    exit 0
}

if (-not $ProjectsRoot) {
    if (-not $env:PROG) { throw 'PROG is not defined. Initialize senv or supply -ProjectsRoot explicitly.' }
    $ProjectsRoot = Join-Path $env:PROG 'git'
}
if ($Bundle -and $Mode -ne 'Snapshot') { throw '-Bundle applies only to -Mode Snapshot.' }
if ($Mode -ne 'Snapshot' -and $PSBoundParameters.ContainsKey('ModifiedSince')) {
    throw '-ModifiedSince applies only to -Mode Snapshot; Restore copies the committed selection without deleting local files.'
}
$selectionSince = [DateTime]::MinValue
if ($Mode -eq 'Snapshot') {
    try {
        $selectionSince = [DateTime]::ParseExact($ModifiedSince, 'yyyy-MM-dd',
            [Globalization.CultureInfo]::InvariantCulture, [Globalization.DateTimeStyles]::None)
    } catch { throw '-ModifiedSince must be a valid date in yyyy-MM-dd format.' }
}
$projects = @($Projects | ForEach-Object { $_ -split ';' } | ForEach-Object { $_.Trim() })
$projectNames = New-Object 'System.Collections.Generic.HashSet[string]' ([StringComparer]::OrdinalIgnoreCase)
if ($projects.Count -eq 0) { throw '-Projects must contain at least one checkout folder name.' }
foreach ($project in $projects) {
    if (-not $project -or $project -in @('.', '..', '.git') -or
        $project.IndexOfAny([IO.Path]::GetInvalidFileNameChars()) -ge 0 -or
        $project.EndsWith('.')) {
        throw "Projects must be direct checkout folder names under ProjectsRoot: $project"
    }
    if (-not $projectNames.Add($project)) { throw "Duplicate checkout folder name: $project" }
}
$excludedFolderPatterns = @(
    'a.alm*',
    'a.tmp*',
    'a.submodule*',
    'a.docs-refresh*',
    'usr*-published-inspect',
    'release-*-preparation',
    'pymupdf-*-lab',
    'presentation-alm-decklight',
    'docs-publication',
    'redered',
    'patched'
)
$excludedFilePatterns = @('*.tar', '*.tar.gz', '*.zip', '*.gz', '*.gzip')
$projectBase = [IO.Path]::GetFullPath($ProjectsRoot).TrimEnd('\')
if (-not $RepositoryRoot) { $RepositoryRoot = Join-Path $projectBase 'UPT-review-state' }
$snapshotRoot = [IO.Path]::GetFullPath($RepositoryRoot).TrimEnd('\')
$gitDirectory = Join-Path $snapshotRoot '.git'

function Test-Within([string]$Candidate, [string]$Parent) {
    return $Candidate.Equals($Parent, [StringComparison]::OrdinalIgnoreCase) -or
        $Candidate.StartsWith($Parent + '\', [StringComparison]::OrdinalIgnoreCase)
}

function Assert-NoLinks([string]$Path) {
    $itemPath = $Path
    while ($itemPath) {
        if (Test-Path -LiteralPath $itemPath) {
            if ((Get-Item -LiteralPath $itemPath -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) {
                throw "Refusing a linked destination path: $itemPath"
            }
        }
        $itemPath = [IO.Path]::GetDirectoryName($itemPath)
    }
}

function Write-Phase([string]$Message) {
    Write-Host ('[{0}] {1}' -f [DateTime]::Now.ToString('HH:mm:ss'), $Message)
}

function Invoke-Git([string[]]$GitArguments, [switch]$Utf8Output) {
    Write-Phase ('Starting git ' + ($GitArguments -join ' '))
    $timer = [Diagnostics.Stopwatch]::StartNew()
    $previousEncoding = [Console]::OutputEncoding
    try {
        # Git's NUL-delimited paths are UTF-8 even in a legacy CMD code page.
        if ($Utf8Output) { [Console]::OutputEncoding = New-Object Text.UTF8Encoding($false) }
        & $gitExe -C $snapshotRoot @GitArguments
        $gitExitCode = $LASTEXITCODE
    } finally {
        if ($Utf8Output) { [Console]::OutputEncoding = $previousEncoding }
    }
    $timer.Stop()
    Write-Phase ('Finished git {0} in {1:N1}s (exit {2})' -f $GitArguments[0], $timer.Elapsed.TotalSeconds, $gitExitCode)
    if ($gitExitCode -ne 0) { throw "Git failed ($gitExitCode): $($GitArguments -join ' ')" }
}

function Test-ExcludedFolder([string]$Name) {
    foreach ($pattern in $excludedFolderPatterns) {
        if ($Name -like $pattern) { return $true }
    }
    return $false
}

function Test-ExcludedFile([string]$Name) {
    foreach ($pattern in $excludedFilePatterns) {
        if ($Name -like $pattern) { return $true }
    }
    return $false
}

function Get-ReviewEntries([string]$Root, [DateTime]$Since = [DateTime]::MinValue) {
    $pending = New-Object 'System.Collections.Generic.Stack[string]'
    $pending.Push($Root)
    $scanTimer = [Diagnostics.Stopwatch]::StartNew()
    [long]$entryCount = 0
    while ($pending.Count -gt 0) {
        foreach ($entry in Get-ChildItem -LiteralPath $pending.Pop() -Force) {
            $entryCount++
            if ($scanTimer.Elapsed.TotalSeconds -ge 10) {
                Write-Phase ('Scanning {0}: {1:N0} entries inspected' -f $Root, $entryCount)
                $scanTimer.Restart()
            }
            if ($entry.PSIsContainer -and (Test-ExcludedFolder $entry.Name)) { continue }
            if (-not $entry.PSIsContainer -and (Test-ExcludedFile $entry.Name)) { continue }
            if (-not $entry.PSIsContainer -and $entry.LastWriteTime -lt $Since) { continue }
            $entry
            if ($entry.PSIsContainer -and $entry.Name -ne '.git' -and
                -not ($entry.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
                $pending.Push($entry.FullName)
            }
        }
    }
}

function Assert-ReviewDirectory([string]$Path, [switch]$AllowMissing,
    [DateTime]$Since = [DateTime]::MinValue, [switch]$PassThru) {
    if (-not (Test-Path -LiteralPath $Path)) {
        if ($AllowMissing) { return }
        throw "Missing review folder: $Path"
    }
    if (-not (Test-Path -LiteralPath $Path -PathType Container)) { throw "Not a directory: $Path" }
    Assert-NoLinks $Path
    foreach ($entry in Get-ReviewEntries $Path -Since $Since) {
        if (($entry.Attributes -band [IO.FileAttributes]::ReparsePoint) -or $entry.Name -eq '.git') {
            throw "Cannot represent this review entry as ordinary Git files: $($entry.FullName)"
        }
        if ($PassThru -and -not $entry.PSIsContainer) { $entry }
    }
}

function Assert-SnapshotLayout([DateTime]$Since = [DateTime]::MinValue) {
    Write-Phase 'Validating snapshot layout and counting included files'
    foreach ($entry in Get-ChildItem -LiteralPath $snapshotRoot -Force) {
        if ($entry.Name -eq '.git') { continue }
        if ($entry.Name -notin $projects -or -not $entry.PSIsContainer) {
            throw "Unexpected snapshot repository content: $($entry.FullName)"
        }
        foreach ($child in Get-ChildItem -LiteralPath $entry.FullName -Force) {
            if ($child.Name -ne '.reviews' -or -not $child.PSIsContainer) {
                throw "Unexpected content outside .reviews: $($child.FullName)"
            }
        }
    }
    [long]$fileCount = 0
    [long]$byteCount = 0
    foreach ($entry in Get-ReviewEntries $snapshotRoot -Since $Since) {
        if ($entry.Attributes -band [IO.FileAttributes]::ReparsePoint) {
            throw "Refusing a state repository containing links: $($entry.FullName)"
        }
        if (-not $entry.PSIsContainer) {
            $fileCount++
            $byteCount += $entry.Length
        }
    }
    Write-Phase ('Snapshot directory has {0:N0} eligible files ({1:N1} MiB)' -f $fileCount, ($byteCount / 1MB))
}

function Assert-TrackedPaths([switch]$PassThru) {
    Write-Phase 'Validating tracked Git paths'
    $trackedText = [string]::Join("`n", @(Invoke-Git @('ls-files', '-z') -Utf8Output))
    [long]$trackedCount = 0
    foreach ($path in ($trackedText -split "`0")) {
        if (-not $path) { continue }
        $trackedCount++
        $allowed = $false
        foreach ($project in $projects) {
            if ($path.StartsWith($project + '/.reviews/', [StringComparison]::Ordinal)) {
                $allowed = $true
            }
        }
        if (-not $allowed) { throw "Unexpected tracked path: $path" }
        if ($PassThru) { $path }
    }
    Write-Phase ('Validated {0:N0} tracked Git paths' -f $trackedCount)
}

function Write-GitPathList([string]$Path, [string[]]$Paths) {
    $literalPaths = @($Paths | ForEach-Object { ':(literal)' + $_ })
    [IO.File]::WriteAllText($Path, ([string]::Join("`0", $literalPaths) + "`0"),
        (New-Object Text.UTF8Encoding($false)))
}

function Copy-ReviewTree([string]$From, [string]$To, [string]$AllowedRoot, [switch]$Mirror,
    [DateTime]$Since = [DateTime]::MinValue) {
    if (-not (Test-Within $To $AllowedRoot) -or $To -eq $AllowedRoot) {
        throw "Copy destination escaped its allowed directory: $To"
    }
    Assert-NoLinks $To
    Write-Phase "Copying $From -> $To"
    $copyTimer = [Diagnostics.Stopwatch]::StartNew()
    $copyArguments = @('/E', '/COPY:DAT', '/DCOPY:DAT', '/XJ', '/XD') +
        $excludedFolderPatterns + @('/XF') + $excludedFilePatterns +
        @('/R:1', '/W:1', '/NFL', '/NDL', '/NJH', '/NJS', '/NP')
    if ($Since -ne [DateTime]::MinValue) {
        $copyArguments += '/MAXAGE:' + $Since.ToString('yyyyMMdd', [Globalization.CultureInfo]::InvariantCulture)
    }
    # /MIR can delete an excluded subtree when its parent is absent from the
    # source. Prune included entries ourselves, keeping excluded descendants
    # and their parent directories. Never recursively delete a directory.
    if ($Mirror -and (Test-Path -LiteralPath $To -PathType Container)) {
        Write-Phase 'Checking destination for included files absent from the source'
        $entries = @(Get-ReviewEntries $To -Since $Since)
        [long]$removedCount = 0
        for ($i = $entries.Count - 1; $i -ge 0; $i--) {
            $entry = $entries[$i]
            $relative = $entry.FullName.Substring($To.TrimEnd('\').Length + 1)
            if (Test-Path -LiteralPath (Join-Path $From $relative)) { continue }
            if ($entry.PSIsContainer) {
                if (@(Get-ChildItem -LiteralPath $entry.FullName -Force).Count -ne 0) { continue }
                [IO.Directory]::Delete($entry.FullName, $false)
            } else {
                Remove-Item -LiteralPath $entry.FullName -Force
            }
            $removedCount++
        }
        Write-Phase ('Removed {0:N0} obsolete included entries; excluded content preserved' -f $removedCount)
    }
    & $robocopyExe $From $To @copyArguments
    $copyExitCode = $LASTEXITCODE
    $copyTimer.Stop()
    Write-Phase ('Finished copy in {0:N1}s (exit {1})' -f $copyTimer.Elapsed.TotalSeconds, $copyExitCode)
    if ($copyExitCode -ge 8) { throw "Robocopy failed ($copyExitCode): $From -> $To" }
}

# Check all projects before changing the state repository or any checkout.
$selectedPaths = New-Object 'System.Collections.Generic.List[string]'
[long]$selectedBytes = 0
if ($Mode -eq 'Snapshot') { Write-Phase "Snapshot cutoff: $ModifiedSince 00:00 local LastWriteTime (inclusive); no upper limit" }
foreach ($project in $projects) {
    $projectRoot = Join-Path $projectBase $project
    $reviewRoot = Join-Path $projectRoot '.reviews'
    if ((Test-Within $snapshotRoot $projectRoot) -or (Test-Within $projectRoot $snapshotRoot)) {
        throw "The state repository must not overlap a project checkout: $projectRoot"
    }
    if (-not (Test-Path -LiteralPath $projectRoot -PathType Container)) { throw "Missing project: $projectRoot" }
    Write-Phase "Validating local review files: $reviewRoot"
    Assert-NoLinks $reviewRoot
    if ($Mode -eq 'Snapshot') {
        foreach ($entry in Assert-ReviewDirectory $reviewRoot -Since $selectionSince -PassThru) {
            $relative = $entry.FullName.Substring($reviewRoot.Length + 1).Replace('\', '/')
            $selectedPaths.Add($project + '/.reviews/' + $relative)
            $selectedBytes += $entry.Length
        }
        Write-Host "$reviewRoot -> $(Join-Path $snapshotRoot ($project + '\.reviews'))"
    } else {
        Assert-ReviewDirectory $reviewRoot -AllowMissing
        Write-Host "Committed $project/.reviews -> $reviewRoot"
    }
}
if ($Mode -eq 'Snapshot') {
    Write-Phase ('Selected {0:N0} files ({1:N1} MiB) after date and exclusion filters' -f $selectedPaths.Count, ($selectedBytes / 1MB))
}
Assert-NoLinks $snapshotRoot
$gitExe = (Get-Command git.exe -CommandType Application -ErrorAction Stop | Select-Object -First 1).Source
$robocopyExe = Join-Path $env:SystemRoot 'System32\robocopy.exe'
$existingRepository = Test-Path -LiteralPath $gitDirectory -PathType Container
if ((Test-Path -LiteralPath $gitDirectory) -and -not $existingRepository) {
    throw 'The state repository requires a standalone .git directory, not a .git file.'
}
if ($existingRepository) {
    Assert-NoLinks $gitDirectory
    $topLevel = [IO.Path]::GetFullPath((Invoke-Git @('rev-parse', '--show-toplevel'))).TrimEnd('\')
    if ($topLevel -ne $snapshotRoot) { throw 'Destination is not a standalone Git repository.' }
    Assert-SnapshotLayout -Since $selectionSince
    Assert-TrackedPaths
} elseif ($Mode -eq 'Restore') {
    throw "Clone or transfer the review-state repository first: $snapshotRoot"
} elseif (Test-Path -LiteralPath $snapshotRoot) {
    if (-not (Test-Path -LiteralPath $snapshotRoot -PathType Container)) {
        throw 'State repository destination must be a directory.'
    }
    # Permit recovery after .git removal, but never adopt unrelated files.
    Assert-SnapshotLayout -Since $selectionSince
}
if ($Mode -eq 'Restore') {
    Invoke-Git @('rev-parse', '--verify', 'HEAD') | Out-Null
    # checkout-index below must use precisely the committed snapshot.
    Invoke-Git @('diff', '--cached', '--quiet', 'HEAD', '--')
}
if ($DryRun) {
    Write-Host "Dry run: $Mode validated; no files, configuration, or commits changed."
    return
}

if (-not $existingRepository) {
    New-Item -ItemType Directory -Path $snapshotRoot -Force | Out-Null
    Invoke-Git @('init', '--initial-branch=main')
    if ($GitUserName) { Invoke-Git @('config', '--local', 'user.name', $GitUserName) }
    if ($GitUserEmail) { Invoke-Git @('config', '--local', 'user.email', $GitUserEmail) }
    Invoke-Git @('config', '--local', 'commit.gpgsign', 'false')
}
if ($OriginUrl) {
    $remotes = @(Invoke-Git @('remote'))
    if ($remotes -notcontains 'origin') {
        Invoke-Git @('remote', 'add', 'origin', $OriginUrl)
    } else {
        Write-Phase 'Existing origin preserved'
    }
    Invoke-Git @('remote', 'get-url', 'origin')
}
Invoke-Git @('config', 'core.autocrlf', 'false')
# This has priority over copied .gitattributes and global filters, including
# when Restore materializes the index into a separate directory.
[IO.File]::WriteAllText((Join-Path $gitDirectory 'info\attributes'), "* -text -filter -ident -working-tree-encoding`n")
$excludeFile = Join-Path $gitDirectory 'info\exclude'
# Stray older copies stay ignored; only the explicit selection is force-added.
$ignoreRules = @('/*/.reviews/**') + @($excludedFolderPatterns | ForEach-Object { $_ + '/' }) + $excludedFilePatterns
foreach ($ignoreRule in $ignoreRules) {
    $ruleExpression = '(?im)^' + [regex]::Escape($ignoreRule) + '\r?$'
    if (-not (Test-Path -LiteralPath $excludeFile) -or
        [IO.File]::ReadAllText($excludeFile) -notmatch $ruleExpression) {
        [IO.File]::AppendAllText($excludeFile, "`n$ignoreRule`n")
    }
}

if ($Mode -eq 'Snapshot') {
    Invoke-Git @('var', 'GIT_AUTHOR_IDENT') | Out-Null
    Invoke-Git @('var', 'GIT_COMMITTER_IDENT') | Out-Null
    foreach ($project in $projects) {
        $source = Join-Path $projectBase ($project + '\.reviews')
        $destination = Join-Path $snapshotRoot ($project + '\.reviews')
        Copy-ReviewTree $source $destination $snapshotRoot -Mirror -Since $selectionSince
    }
    Write-Phase 'All selected review folders copied; beginning post-copy validation'
    Assert-SnapshotLayout -Since $selectionSince
    $trackedPaths = @(Assert-TrackedPaths -PassThru)
    $selectedSet = New-Object 'System.Collections.Generic.HashSet[string]' ([StringComparer]::Ordinal)
    foreach ($path in $selectedPaths) { $selectedSet.Add($path) | Out-Null }
    $removedPaths = @($trackedPaths | Where-Object { -not $selectedSet.Contains($_) })
    $stagingRoot = Join-Path $gitDirectory 'upt-review-staging'
    Assert-NoLinks $stagingRoot
    New-Item -ItemType Directory -Path $stagingRoot -Force | Out-Null
    Write-Phase ('Untracking {0:N0} paths outside the current selection; local files remain' -f $removedPaths.Count)
    if ($removedPaths.Count -gt 0) {
        $removeList = Join-Path $stagingRoot 'removed.paths'
        Write-GitPathList $removeList $removedPaths
        Invoke-Git @('rm', '--cached', '--force', '--ignore-unmatch',
            ('--pathspec-from-file=' + $removeList), '--pathspec-file-nul')
    }
    Write-Phase ('Staging {0:N0} explicitly selected files; older files are not hashed' -f $selectedPaths.Count)
    if ($selectedPaths.Count -gt 0) {
        $addList = Join-Path $stagingRoot 'selected.paths'
        Write-GitPathList $addList $selectedPaths.ToArray()
        Invoke-Git @('add', '--verbose', '--force',
            ('--pathspec-from-file=' + $addList), '--pathspec-file-nul')
    }
    Write-Phase 'Checking staged changes'
    & $gitExe -C $snapshotRoot diff --cached --quiet --exit-code
    $diffExitCode = $LASTEXITCODE
    Write-Phase "Finished checking staged changes (exit $diffExitCode)"
    if ($diffExitCode -notin @(0, 1)) { throw "Unable to inspect staged changes ($diffExitCode)." }
    & $gitExe -C $snapshotRoot rev-parse --verify --quiet HEAD | Out-Null
    $headExitCode = $LASTEXITCODE
    if ($headExitCode -notin @(0, 1)) { throw "Unable to inspect the current snapshot commit ($headExitCode)." }
    if ($diffExitCode -eq 1 -or $headExitCode -eq 1) {
        Invoke-Git @('commit', '--allow-empty', '-m', 'chore(reviews): snapshot local review state',
            '-m', "Selected files last modified on or after $ModifiedSince (local time).")
    } else {
        Write-Host 'No review-state changes to commit.'
    }
    Write-Host "Review-state repository: $snapshotRoot"
    if ($Bundle) {
        $bundlePath = $snapshotRoot + '.bundle'
        Invoke-Git @('bundle', 'create', '--progress', $bundlePath, '--all')
        Write-Host "Transfer bundle: $bundlePath"
    }
    return
}

$transferId = [DateTime]::UtcNow.ToString('yyyyMMddTHHmmssfffZ') + '-' + [guid]::NewGuid().ToString('N').Substring(0, 8)
$transferRoot = Join-Path $gitDirectory ('upt-review-transfers\' + $transferId)
$incomingRoot = Join-Path $transferRoot 'incoming'
$beforeRoot = Join-Path $transferRoot 'before'
Assert-NoLinks $transferRoot
New-Item -ItemType Directory -Path $incomingRoot -Force | Out-Null
$prefix = $incomingRoot.Replace('\', '/') + '/'
Invoke-Git @('checkout-index', '--all', ('--prefix=' + $prefix))
foreach ($project in $projects) {
    $incomingReviews = Join-Path $incomingRoot ($project + '\.reviews')
    New-Item -ItemType Directory -Path $incomingReviews -Force | Out-Null
    Assert-ReviewDirectory $incomingReviews
}
$previous = [ordered]@{}
# Finish every backup before the first restore, keeping both restore input and
# previous state inside this local repository's .git, outside versioned files.
foreach ($project in $projects) {
    $reviewRoot = Join-Path $projectBase ($project + '\.reviews')
    $previous[$project] = Test-Path -LiteralPath $reviewRoot -PathType Container
    if ($previous[$project]) {
        Copy-ReviewTree $reviewRoot (Join-Path $beforeRoot ($project + '\.reviews')) $transferRoot
    }
}
$manifest = [ordered]@{
    schema = 1
    projects_root = $projectBase
    commit = (Invoke-Git @('rev-parse', 'HEAD'))
    previously_present = $previous
}
[IO.File]::WriteAllText((Join-Path $transferRoot 'restore.json'), ($manifest | ConvertTo-Json -Depth 4))
Write-Host "Restore backup and input: $transferRoot"
foreach ($project in $projects) {
    $source = Join-Path $incomingRoot ($project + '\.reviews')
    $destination = Join-Path $projectBase ($project + '\.reviews')
    Copy-ReviewTree $source $destination (Join-Path $projectBase $project)
}
Write-Host "Restored selected review files under $projectBase; no local files deleted."
