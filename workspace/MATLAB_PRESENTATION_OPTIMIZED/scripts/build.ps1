param([switch]$UsePreparedFigures)
$ErrorActionPreference = 'Stop'

function Invoke-Step([string]$Executable, [string[]]$Arguments) {
    & $Executable @Arguments
    if ($LASTEXITCODE -ne 0) { throw "Build failed ($LASTEXITCODE) at $Executable $Arguments" }
}

if (-not $UsePreparedFigures) {
    Invoke-Step python @((Join-Path $PSScriptRoot 'prepare_evidence.py'))
}
Invoke-Step powershell @('-NoProfile','-ExecutionPolicy','Bypass','-File',(Join-Path $PSScriptRoot 'office.ps1'),'-Action','Template')
Invoke-Step node @((Join-Path $PSScriptRoot 'build_deck.cjs'))
Invoke-Step python @((Join-Path $PSScriptRoot 'assemble_office_deck.py'))
Invoke-Step powershell @('-NoProfile','-ExecutionPolicy','Bypass','-File',(Join-Path $PSScriptRoot 'office.ps1'),'-Action','Export')
if (-not $UsePreparedFigures) {
    Invoke-Step python @((Join-Path $PSScriptRoot 'verify_delivery.py'))
}
