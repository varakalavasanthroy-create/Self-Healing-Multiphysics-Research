param([Parameter(Mandatory=$true)][string]$Instruction)
$ErrorActionPreference = 'Stop'
$base = Split-Path -Parent $PSScriptRoot
$token = (Get-Content -LiteralPath (Join-Path $base 'data\local_token.txt') -Raw).Trim()
$payload = @{kind='research'; instruction=$Instruction} | ConvertTo-Json
Invoke-RestMethod -Uri 'http://127.0.0.1:8765/jobs' -Method POST -ContentType 'application/json' -Headers @{Authorization="Bearer $token"} -Body $payload
