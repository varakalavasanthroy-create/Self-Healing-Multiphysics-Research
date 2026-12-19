$ErrorActionPreference = 'Stop'
$base = Split-Path $PSScriptRoot -Parent
$root = (Resolve-Path (Join-Path $base '..\..\..')).Path
$user = [Security.Principal.WindowsIdentity]::GetCurrent().Name
$action = New-ScheduledTaskAction -Execute (Join-Path $root '.venv\Scripts\python.exe') -Argument ('"' + (Join-Path $base 'scripts\supervisor.py') + '"') -WorkingDirectory $root
$logon = New-ScheduledTaskTrigger -AtLogOn -User $user
$repeat = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) -RepetitionInterval (New-TimeSpan -Minutes 1)
$principal = New-ScheduledTaskPrincipal -UserId $user -LogonType Interactive -RunLevel Limited
$settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Minutes 2) -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 1)
$name = 'SHC-Research-AI-Supervisor'
if (Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue) { throw 'Task already exists; inspect before replacing.' }
Register-ScheduledTask -TaskName $name -Action $action -Trigger @($logon,$repeat) -Principal $principal -Settings $settings -Description 'Local Ollama, private OmniRoute and metadata monitor; no solver restart or job submission.' | Out-Null
Export-ScheduledTask -TaskName $name | Set-Content -LiteralPath (Join-Path $base 'reports\ai-supervisor-task.xml') -Encoding UTF8
Start-ScheduledTask -TaskName $name
Write-Output 'Installed least-privilege login task. An unattended reboot still requires an interactive login.'
