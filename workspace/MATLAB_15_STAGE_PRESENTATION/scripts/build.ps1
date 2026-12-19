param([switch]$UsePreparedFigures)
$ErrorActionPreference = 'Stop'

function Invoke-BuildStep([string]$Command, [string[]]$Arguments) {
    & $Command @Arguments
    if ($LASTEXITCODE -ne 0) { throw "Build step failed ($LASTEXITCODE): $Command $Arguments" }
}

if (-not $UsePreparedFigures) {
    Invoke-BuildStep python @((Join-Path $PSScriptRoot 'inspect_inputs.py'))
    Invoke-BuildStep python @((Join-Path $PSScriptRoot 'prepare_sources.py'))
}
Invoke-BuildStep node @((Join-Path $PSScriptRoot 'build_deck.cjs'))
Invoke-BuildStep python @((Join-Path $PSScriptRoot 'insert_office_math.py'))
Invoke-BuildStep powershell @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', (Join-Path $PSScriptRoot 'export_powerpoint.ps1'))
if (-not $UsePreparedFigures) {
    Invoke-BuildStep python @((Join-Path $PSScriptRoot 'verify_deck.py'))
}
