param(
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$AgentArguments
)

# Convenience entry point. No installation or persistent environment change.
$taskPythonCommand = Get-Command python, python3 -CommandType Application -ErrorAction SilentlyContinue |
    Where-Object { $_.Source -notmatch '[\\/]Microsoft[\\/]WindowsApps[\\/]' } | Select-Object -First 1
$taskBundledPython = Join-Path $env:USERPROFILE '.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe'
if ($taskPythonCommand) {
    $taskPythonExecutable = $taskPythonCommand.Source
} elseif (Test-Path -LiteralPath $taskBundledPython -PathType Leaf) {
    $taskPythonExecutable = $taskBundledPython
} else {
    Write-Error 'Python 3.11+ was not found. Install Python or run the module with an explicit Python executable.'
    exit 2
}

$taskPriorPythonPath = $env:PYTHONPATH
$taskSourcePath = Join-Path $PSScriptRoot 'src'
$taskAgentExitCode = 2
try {
    $env:PYTHONPATH = if ($taskPriorPythonPath) { $taskSourcePath + [IO.Path]::PathSeparator + $taskPriorPythonPath } else { $taskSourcePath }
    & $taskPythonExecutable -m shm_agents @AgentArguments
    if ($?) {
        $taskAgentExitCode = $LASTEXITCODE
    } else {
        $taskAgentExitCode = if ($null -ne $LASTEXITCODE -and $LASTEXITCODE -ne 0) { $LASTEXITCODE } else { 2 }
    }
} catch {
    [Console]::Error.WriteLine('Agent launcher failed: ' + $_.Exception.Message)
    $taskAgentExitCode = 2
} finally {
    $env:PYTHONPATH = $taskPriorPythonPath
}
exit $taskAgentExitCode
