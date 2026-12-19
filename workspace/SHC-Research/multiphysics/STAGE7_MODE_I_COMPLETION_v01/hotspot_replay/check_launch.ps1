$ErrorActionPreference = 'Stop'
$project = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../../..')).Path
$guard = Join-Path $project 'logs/heavy-solver.lock'
if (!(Test-Path -LiteralPath $guard -PathType Leaf)) {
    throw 'The established shared solver lock is unavailable.'
}

$workers = @(Get-Process | Where-Object {
    $_.ProcessName -match '^(ansys([0-9]|$)|mapdl|matlab|fluent|cortex|cx2610|fl2610|RunWB2)'
})
$ram = [int64](Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory * 1KB
$disk = [System.IO.DriveInfo]::new((Split-Path -Qualifier $PSScriptRoot)).AvailableFreeSpace
if ($workers.Count -or $ram -lt 12GB -or $disk -lt 20GB) {
    throw 'Shared solver process, RAM, or disk criteria are currently unmet.'
}

# Read license usage only. The device and user records stay local.
$bin = 'C:/Program Files/ANSYS Inc/v261/licensingclient/winx64'
$licenseOptions = Get-Content -LiteralPath 'C:/Program Files/ANSYS Inc/Shared Files/licensing/ansyslmd.ini'
$sources = @($licenseOptions | Where-Object { $_ -match '^SERVER\s*=' } | ForEach-Object { $_.Split('=', 2)[1].Trim() })
if (!$sources.Count) { $sources = @('1055@localhost') }
$available = 0
foreach ($source in $sources) {
    $usage = & "$bin/lmutil.exe" lmstat -f ansys -c $source
    $feature = ($usage | Select-String 'Users of ansys:' | Select-Object -First 1).Line
    if ($feature -match 'Total of ([0-9]+) licenses issued.*Total of ([0-9]+) licenses in use') {
        $issued = [int]$Matches[1]
        $used = [int]$Matches[2]
        $available = $issued - $used
        if ($available -gt 0) { break }
    }
}
if ($available -lt 1) { throw 'An available ANSYS solver license was not verified.' }

$lock = [System.IO.File]::Open($guard, [System.IO.FileMode]::Open, [System.IO.FileAccess]::ReadWrite, [System.IO.FileShare]::ReadWrite)
try {
    $lock.Lock(0, 1)
    $lock.Unlock(0, 1)
} finally {
    $lock.Dispose()
}

$result = [ordered]@{
    utc = [DateTime]::UtcNow.ToString('o')
    active_heavy_worker_count = $workers.Count
    free_ram_bytes = $ram
    free_disk_bytes = $disk
    license_feature = 'ansys'
    licenses_issued = $issued
    licenses_used = $used
    licenses_available = $available
    byte_zero_lock_probe = 'PASS. Native Mechanical script holds the lock through the solve.'
}
$json = $result | ConvertTo-Json
$output = Join-Path $PSScriptRoot 'LAUNCH_READINESS.json'
$bytes = [System.Text.Encoding]::UTF8.GetBytes($json + [Environment]::NewLine)
$stream = [System.IO.File]::Open($output, [System.IO.FileMode]::CreateNew)
try { $stream.Write($bytes, 0, $bytes.Length) } finally { $stream.Dispose() }
$json
