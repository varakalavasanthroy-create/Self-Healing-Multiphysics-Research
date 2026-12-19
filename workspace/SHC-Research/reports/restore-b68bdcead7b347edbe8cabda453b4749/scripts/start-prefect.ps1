$ErrorActionPreference='Stop'
$projectRoot=Split-Path $PSScriptRoot -Parent
$env:PREFECT_HOME=Join-Path $projectRoot '.prefect'
$env:PREFECT_SERVER_ANALYTICS_ENABLED='false'
& (Join-Path $projectRoot '.venv\Scripts\prefect.exe') server start --host 127.0.0.1 --port 4200
