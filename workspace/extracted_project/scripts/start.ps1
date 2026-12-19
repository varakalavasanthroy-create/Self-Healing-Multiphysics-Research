$ErrorActionPreference = 'Stop'
$base = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $base
if (-not (Test-Path -LiteralPath (Join-Path $base 'config.json'))) {
    Write-Error 'Copy config.example.json to config.json and verify project_root first.'
    exit 1
}
$py = (& py -3.12 -c "import sys; print(sys.executable)" 2>$null)
if (-not $py) { Write-Error 'Python 3.12 is required. Check py -0p.'; exit 1 }
& $py (Join-Path $base 'shc_controller.py') serve
