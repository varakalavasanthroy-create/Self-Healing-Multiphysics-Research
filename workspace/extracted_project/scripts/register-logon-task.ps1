# Run ONLY with your institution's authorization for unattended software.
# Launches at user logon; not before logon. Does not elevate privileges.
$ErrorActionPreference = 'Stop'
$base = Split-Path -Parent $PSScriptRoot
$config = Join-Path $base 'config.json'
if (-not (Test-Path -LiteralPath $config)) { throw 'First create and check config.json' }
$action = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument ('-NoProfile -File "' + (Join-Path $base 'scripts\start.ps1') + '"') -WorkingDirectory $base
$trigger = New-ScheduledTaskTrigger -AtLogOn -User ([System.Security.Principal.WindowsIdentity]::GetCurrent().Name)
$settings = New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Seconds 0) -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 2)
Register-ScheduledTask -TaskName 'SHC-Research-Controller' -Action $action -Trigger $trigger -Settings $settings -Description 'Local-only research workflow controller. No solver jobs without approval.' -Force
Write-Host 'Task registered for current user logon. No task was started. Verify in Task Scheduler.'
