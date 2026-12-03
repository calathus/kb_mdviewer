# Local development bootstrap only. No system or production changes.
[CmdletBinding()]
param([switch]$Install, [switch]$InstallBrowser, [switch]$AllowDownloads, [string]$WheelDir, [switch]$Test)
$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent $PSScriptRoot
function Invoke-Checked {
    param([string]$Exe, [string[]]$Arguments)
    & $Exe @Arguments
    if ($LASTEXITCODE -ne 0) { throw "Command failed ($LASTEXITCODE): $Exe" }
}
Push-Location -LiteralPath $Root
try {
    if (-not (Test-Path -LiteralPath 'pyproject.toml' -PathType Leaf)) { throw 'Not a project checkout.' }
    if ($WheelDir -and -not $Install) { throw '-WheelDir requires -Install.' }
    if ($AllowDownloads -and -not ($Install -or $InstallBrowser)) { throw '-AllowDownloads requires -Install or -InstallBrowser.' }
    if ($InstallBrowser -and -not $AllowDownloads) { throw '-InstallBrowser requires -AllowDownloads.' }
    if (($Install -or $InstallBrowser -or $Test) -and -not (Test-Path -LiteralPath 'requirements-dev.txt' -PathType Leaf)) { throw 'Missing requirements-dev.txt.' }
    $Venv = Join-Path $Root '.venv'
    if (-not (Test-Path -LiteralPath $Venv)) {
        $Check = 'import sys; assert sys.version_info >= (3,10)'
        if (Get-Command py -ErrorAction SilentlyContinue) {
            Invoke-Checked -Exe 'py' -Arguments @('-3','-c',$Check)
            Invoke-Checked -Exe 'py' -Arguments @('-3','-m','venv',$Venv)
        } elseif (Get-Command python -ErrorAction SilentlyContinue) {
            Invoke-Checked -Exe 'python' -Arguments @('-c',$Check)
            Invoke-Checked -Exe 'python' -Arguments @('-m','venv',$Venv)
        } else { throw 'Python 3.10+ required.' }
    }
    $Python = Join-Path $Venv 'Scripts\python.exe'
    if (-not (Test-Path -LiteralPath $Python -PathType Leaf)) { throw 'Existing .venv is invalid; inspect it, do not overwrite it.' }
    Invoke-Checked -Exe $Python -Arguments @('-c','import sys; assert sys.version_info >= (3,10) and sys.prefix != sys.base_prefix; print(sys.executable, sys.version.split()[0])')
    Invoke-Checked -Exe $Python -Arguments @('-m','pip','--version')
    if ($Install) {
        $Opts = @()
        if ($AllowDownloads) { $Opts += @('--index-url', 'https://pypi.org/simple') } else { $Opts += '--no-index' }
        if ($WheelDir) {
            if (-not (Test-Path -LiteralPath $WheelDir -PathType Container)) { throw 'Wheel directory not found.' }
            $Opts += @('--find-links',$WheelDir)
        }
        Invoke-Checked -Exe $Python -Arguments (@('-m','pip','--disable-pip-version-check','install') + $Opts + @('-r','requirements-dev.txt'))
        Invoke-Checked -Exe $Python -Arguments (@('-m','pip','--disable-pip-version-check','install') + $Opts + @('--no-build-isolation','--no-deps','-e','.'))
    }
    if ($InstallBrowser) {
        $PreviousBrowserPath = $env:PLAYWRIGHT_BROWSERS_PATH
        try {
            $env:PLAYWRIGHT_BROWSERS_PATH = '0'
            Invoke-Checked -Exe $Python -Arguments @('-m','playwright','install','--only-shell','chromium')
        } finally {
            $env:PLAYWRIGHT_BROWSERS_PATH = $PreviousBrowserPath
        }
    }
    if ($Test) { Invoke-Checked -Exe $Python -Arguments @('-m','pytest') }
    Write-Host "Development environment available at $Venv"
} finally { Pop-Location }
