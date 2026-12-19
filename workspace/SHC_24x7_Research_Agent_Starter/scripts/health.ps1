$ErrorActionPreference = 'Continue'
$services = [ordered]@{
    'SHC Controller'=8765
    'OpenClaw (observed configured port)'=52981
    'Ollama'=11434
    'Prefect (common default)'=4200
    'n8n'=5678
    'Grafana'=3000
    'Streamlit'=8501
    'Pixel Office'=19000
}
foreach($name in $services.Keys) {
    $port = $services[$name]
    $matches = @(Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue)
    [PSCustomObject]@{Service=$name; Port=$port; Listening=($matches.Count -gt 0)}
}
Write-Host 'Note: Listening is not an end-to-end health check.'
