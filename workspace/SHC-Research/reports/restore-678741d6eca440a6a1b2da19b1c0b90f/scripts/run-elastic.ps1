$ErrorActionPreference='Stop'
$projectRoot=Split-Path $PSScriptRoot -Parent
Set-Location $projectRoot
$env:PREFECT_API_URL='http://127.0.0.1:4200/api'
$env:PREFECT_HOME=Join-Path $projectRoot '.prefect'
$env:PYTHONPATH=$projectRoot
& .\.venv\Scripts\python.exe workflows\elastic.py cases\elastic-test.json
exit $LASTEXITCODE
