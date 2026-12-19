$ErrorActionPreference='Stop'
$projectRoot=Split-Path $PSScriptRoot -Parent
$mutex=New-Object System.Threading.Mutex($false,'Local\SHCResearchWatchdog')
if(-not $mutex.WaitOne(0)){exit 0}
try {
    $env:PREFECT_HOME=Join-Path $projectRoot '.prefect'
    $env:PREFECT_API_URL='http://127.0.0.1:4200/api'
    $env:PREFECT_SERVER_ANALYTICS_ENABLED='false'
    $processes=@(Get-CimInstance Win32_Process | Where-Object {$_.CommandLine -and $_.CommandLine.Contains($projectRoot)})
    $healthy=$false
    try { $healthy=(Invoke-RestMethod 'http://127.0.0.1:4200/api/health' -TimeoutSec 5) -eq $true } catch {}
    $server=@($processes | Where-Object {$_.CommandLine -match 'server\s+start'})
    $actions=@()
    if(-not $healthy -and $server.Count -eq 0){
        $stamp=Get-Date -Format 'yyyyMMdd-HHmmss'
        Start-Process -FilePath (Join-Path $projectRoot '.venv\Scripts\prefect.exe') -ArgumentList 'server','start','--host','127.0.0.1','--port','4200' -WorkingDirectory $projectRoot -WindowStyle Hidden -RedirectStandardOutput (Join-Path $projectRoot "logs\server-$stamp.log") -RedirectStandardError (Join-Path $projectRoot "logs\server-$stamp.err")
        $actions+='Started missing server'
    }
    # Never restart a live but unhealthy server: it may own an active solver run.
    $worker=@($processes | Where-Object {$_.CommandLine -match 'scripts[\\/]serve\.py'})
    if($healthy -and $worker.Count -eq 0){
        $stamp=Get-Date -Format 'yyyyMMdd-HHmmss'
        Start-Process -FilePath (Join-Path $projectRoot '.venv\Scripts\python.exe') -ArgumentList '-u',(Join-Path $projectRoot 'scripts\serve.py') -WorkingDirectory $projectRoot -WindowStyle Hidden -RedirectStandardOutput (Join-Path $projectRoot "logs\worker-$stamp.log") -RedirectStandardError (Join-Path $projectRoot "logs\worker-$stamp.err")
        $actions+='Started missing worker'
    }
    [pscustomobject]@{time=(Get-Date).ToString('o');apiHealthy=$healthy;serverProcesses=$server.Count;workerProcesses=$worker.Count;actions=$actions} | ConvertTo-Json | Set-Content (Join-Path $projectRoot 'reports\watchdog.json')
} finally {$mutex.ReleaseMutex();$mutex.Dispose()}
