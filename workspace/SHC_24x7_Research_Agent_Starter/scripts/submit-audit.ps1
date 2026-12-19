$ErrorActionPreference = 'Stop'
$base = Split-Path -Parent $PSScriptRoot
$tokenPath = Join-Path $base 'data\local_token.txt'
if (-not (Test-Path -LiteralPath $tokenPath)) {
    Write-Error 'Controller has not created its local token yet. Run scripts/start.ps1 first.'
    exit 1
}
$token = (Get-Content -LiteralPath $tokenPath -Raw).Trim()
$payload = @{kind='audit'; instruction='Read-only inventory of existing ANSYS Fluent, Mechanical, MATLAB, and literature artifacts'} | ConvertTo-Json
Invoke-RestMethod -Uri 'http://127.0.0.1:8765/jobs' -Method POST -ContentType 'application/json' -Headers @{Authorization="Bearer $token"} -Body $payload
