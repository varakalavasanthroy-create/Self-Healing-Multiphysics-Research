$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$render = Join-Path $root 'rendered_slides'
$null = New-Item -ItemType Directory -Force $render
$stem = 'MATLAB_Self_Healing_15_Stage_Editorial'
$app = New-Object -ComObject PowerPoint.Application
$deck = $null
try {
    $deck = $app.Presentations.Open((Join-Path $root "$stem.pptx"),-1,0,0)
    $deck.SaveAs((Join-Path $root "$stem.pdf"),32)
    foreach ($page in $deck.Slides) {
        $page.Export((Join-Path $render ('slide-{0:d2}.png' -f [int]$page.SlideIndex)),'PNG',1920,1080)
    }
    Write-Output "PowerPoint $($app.Version) exported $($deck.Slides.Count) slides."
} finally {
    if ($deck) { $deck.Close() }
    [void][Runtime.InteropServices.Marshal]::ReleaseComObject($app)
}
