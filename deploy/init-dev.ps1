# Local development bootstrap only. No system or production changes.
[CmdletBinding()]
param([switch]$Install, [switch]$AllowDownloads, [string]$WheelDir, [switch]$Test)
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
    if (($AllowDownloads -or $WheelDir) -and -not $Install) { throw 'Download and wheel options require -Install.' }
    if (($Install -or $Test) -and -not (Test-Path -LiteralPath 'requirements-dev.txt' -PathType Leaf)) { throw 'requirements-dev.txt not yet defined; complete S001 dependency setup.' }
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
        if (-not $AllowDownloads) { $Opts += '--no-index' }
        if ($WheelDir) {
            if (-not (Test-Path -LiteralPath $WheelDir -PathType Container)) { throw 'Wheel directory not found.' }
            $Opts += @('--find-links',$WheelDir)
        }
        Invoke-Checked -Exe $Python -Arguments (@('-m','pip','--disable-pip-version-check','install') + $Opts + @('-r','requirements-dev.txt'))
        Invoke-Checked -Exe $Python -Arguments (@('-m','pip','--disable-pip-version-check','install') + $Opts + @('--no-build-isolation','--no-deps','-e','.'))
    }
    if ($Test) { Invoke-Checked -Exe $Python -Arguments @('-m','pytest') }
    Write-Host "Development environment available at $Venv"
    if (-not (Test-Path -LiteralPath 'requirements-dev.txt')) { Write-Host 'Bootstrap only: dependency manifest and viewer are pending S001.' }
} finally { Pop-Location }
