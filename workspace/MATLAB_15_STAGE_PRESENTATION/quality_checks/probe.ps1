$ErrorActionPreference = 'Stop'
$powerpoint = New-Object -ComObject PowerPoint.Application
$qa = (Resolve-Path $PSScriptRoot).Path
try {
    foreach ($f in (Get-ChildItem $qa -Filter 'math_range_*.pptx')) {
        try {
            $deck = $powerpoint.Presentations.Open($f.FullName, -1, 0, 0)
            Write-Output "$($f.Name) OPEN"
            $deck.Close()
        } catch {
            Write-Output "$($f.Name) FAILED $($_.Exception.Message)"
        }
    }
} finally {
    [void][Runtime.InteropServices.Marshal]::ReleaseComObject($powerpoint)
}
