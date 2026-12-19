$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$node = 'C:\Users\Admin\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin\node.exe'
$entry = Join-Path $root 'n8n\node_modules\n8n\bin\n8n'
$data = Join-Path $root 'n8n\desktop-data'
$env:N8N_HOST = '127.0.0.1'
$env:N8N_LISTEN_ADDRESS = '127.0.0.1'
$env:N8N_PORT = '5678'
$env:N8N_PROTOCOL = 'http'
$env:N8N_SECURE_COOKIE = 'false'
$env:N8N_USER_FOLDER = $data
$env:N8N_DIAGNOSTICS_ENABLED = 'false'
$env:N8N_PERSONALIZATION_ENABLED = 'false'
New-Item -ItemType Directory -Force -Path $data | Out-Null
Set-Location (Join-Path $root 'n8n')
$mutex = New-Object System.Threading.Mutex($false,'Local\SHCResearchN8n')
if (-not $mutex.WaitOne(0)) { $mutex.Dispose(); exit 0 }
try {
    $stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
    $listener = Get-NetTCPConnection -LocalPort 5678 -State Listen -ErrorAction SilentlyContinue
    if ($listener) {
        $existing = Get-CimInstance Win32_Process -Filter "ProcessId=$($listener.OwningProcess)"
        if ($listener.LocalAddress -ne '127.0.0.1' -or $existing.CommandLine -notlike "*$entry*start*") {
            throw 'Port 5678 belongs to an unexpected process or interface; manual inspection required.'
        }
        # Task Scheduler may stop the PowerShell parent while leaving Node alive.
        # Adopt the known local child rather than launching a duplicate instance.
        Wait-Process -Id $existing.ProcessId -ErrorAction SilentlyContinue
        $serviceExit = 1
    } else {
        & $node $entry start *> (Join-Path $root "logs\n8n-$stamp.log")
        $serviceExit = $LASTEXITCODE
    }
} finally {
    $mutex.ReleaseMutex()
    $mutex.Dispose()
}
exit $serviceExit
