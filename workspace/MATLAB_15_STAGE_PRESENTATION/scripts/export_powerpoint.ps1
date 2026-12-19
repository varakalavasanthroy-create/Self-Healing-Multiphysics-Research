param()
$ErrorActionPreference = 'Stop'
$outputRoot = Split-Path $PSScriptRoot -Parent
$stem = 'MATLAB_Self_Healing_15_Stage_Presentation'
$presentationRoot = Join-Path $outputRoot 'presentation'
$renderRoot = Join-Path $outputRoot 'rendered_slides'
$null = New-Item -ItemType Directory -Force $presentationRoot, $renderRoot
$powerpoint = New-Object -ComObject PowerPoint.Application
$deck = $null
try {
    $source = Join-Path $presentationRoot "$stem.pptx"
    $deck = $powerpoint.Presentations.Open((Resolve-Path $source).Path, -1, 0, 0)
    $deck.SaveAs((Join-Path $presentationRoot "$stem.pdf"), 32)
    foreach ($slide in $deck.Slides) {
        $png = Join-Path $renderRoot ('slide-{0:d2}.png' -f [int]$slide.SlideIndex)
        $slide.Export($png, 'PNG', 1920, 1080)
    }
    Write-Output "PowerPoint $($powerpoint.Version) exported $($deck.Slides.Count) slides and PDF."
} finally {
    if ($deck) { $deck.Close() }
    [void][Runtime.InteropServices.Marshal]::ReleaseComObject($powerpoint)
}
