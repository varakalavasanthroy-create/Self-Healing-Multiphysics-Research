$ErrorActionPreference = 'Stop'
$base = Split-Path $PSScriptRoot -Parent
$private = Join-Path $base 'private'
New-Item -ItemType Directory -Force $private | Out-Null
$identity = [Security.Principal.WindowsIdentity]::GetCurrent().Name
& icacls.exe $private /inheritance:r /grant:r "${identity}:(OI)(CI)F" 'SYSTEM:(OI)(CI)F' | Out-Null
if ($LASTEXITCODE -ne 0) { throw 'Could not protect private directory' }
$path = Join-Path $private 'runtime-secrets.xml'
if (-not (Test-Path -LiteralPath $path)) {
    $values = @{}
    foreach ($name in @('JWT_SECRET','INITIAL_PASSWORD','STORAGE_ENCRYPTION_KEY','SHC_EVENT_SECRET')) {
        $bytes = New-Object byte[] 32
        [Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($bytes)
        $values[$name] = ConvertTo-SecureString ([BitConverter]::ToString($bytes).Replace('-', '')) -AsPlainText -Force
    }
    $values | Export-Clixml -LiteralPath $path
}
$hermes = 'C:\Users\Admin\AppData\Local\hermes\config.yaml'
if (-not (Test-Path (Join-Path $private 'hermes-before.yaml'))) { Copy-Item -LiteralPath $hermes -Destination (Join-Path $private 'hermes-before.yaml') }
foreach ($task in @('SHC-Research-Watchdog','SHC-Research-n8n')) {
    $target = Join-Path $private "$task-before.xml"
    if (-not (Test-Path $target)) { Export-ScheduledTask -TaskName $task | Set-Content -LiteralPath $target -Encoding UTF8 }
}
Write-Output 'Private DPAPI secrets and existing task/configuration snapshots prepared.'
