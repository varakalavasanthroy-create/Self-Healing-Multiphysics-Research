$ErrorActionPreference = 'Stop'
$stem = 'MATLAB_Self_Healing_15_Stage_Original_Figures'
$render = Join-Path $PSScriptRoot 'rendered_slides'
$null = New-Item -ItemType Directory -Force $render
$app = New-Object -ComObject PowerPoint.Application
$deck = $null
try {
    $deck = $app.Presentations.Open((Join-Path $PSScriptRoot "$stem.pptx"), -1, 0, 0)
    $deck.SaveAs((Join-Path $PSScriptRoot "$stem.pdf"), 32)
    foreach ($page in $deck.Slides) {
        $page.Export((Join-Path $render ('slide-{0:d2}.png' -f [int]$page.SlideIndex)), 'PNG', 1920, 1080)
    }
    Write-Output "PowerPoint $($app.Version) exported $($deck.Slides.Count) slides."
} finally {
    if ($deck) { $deck.Close() }
    [void][Runtime.InteropServices.Marshal]::ReleaseComObject($app)
}
