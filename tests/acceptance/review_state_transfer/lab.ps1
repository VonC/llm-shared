# Isolated Windows/Git acceptance cases; never reads the live checkout reviews.
$PSModuleAutoloadingPreference = 'None'
Import-Module Microsoft.PowerShell.Management
Import-Module Microsoft.PowerShell.Utility
$ErrorActionPreference = 'Stop'
$logRoot = Join-Path $env:TEMP ('review-state-acceptance-' + [guid]::NewGuid().ToString('N').Substring(0, 8))
New-Item -ItemType Directory -Path $logRoot | Out-Null
foreach ($case in @('dates', 'exclusions', 'roundtrip', 'launcher')) {
    $script = Join-Path $PSScriptRoot ('test_' + $case + '.ps1')
    $log = Join-Path $logRoot ($case + '.log')
    $previousPreference = $ErrorActionPreference
    try {
        $ErrorActionPreference = 'Continue'
        & powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File $script > $log 2>&1
        $caseExit = $LASTEXITCODE
    } finally { $ErrorActionPreference = $previousPreference }
    if ($caseExit -ne 0) {
        Get-Content -LiteralPath $log -Tail 30
        throw "Acceptance case failed: $case. Full log: $log"
    }
    Write-Host "PASS: $case"
}
Write-Host "Acceptance logs and retained fixture locations: $logRoot"
