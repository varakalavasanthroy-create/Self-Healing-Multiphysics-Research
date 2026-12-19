param([Parameter(Mandatory=$true)][string]$PptxPath,[Parameter(Mandatory=$true)][string]$ExportDir)
$ErrorActionPreference = 'Stop'
$null = New-Item -ItemType Directory -Path $ExportDir -Force
$powerPoint = New-Object -ComObject PowerPoint.Application
$seminarDeck = $null
try {
    $seminarDeck = $powerPoint.Presentations.Open($PptxPath, -1, 0, 0)
    $seminarDeck.SaveAs((Join-Path $ExportDir 'Self_Healing_Composite_Seminar_Revised.pdf'), 32)
    $renderDir = Join-Path $ExportDir 'rendered'
    $null = New-Item -ItemType Directory -Path $renderDir -Force
    $textEvidence = @()
    foreach ($seminarSlide in $seminarDeck.Slides) {
        $seminarSlide.Export((Join-Path $renderDir ('slide-{0:d2}.png' -f [int]$seminarSlide.SlideIndex)), 'PNG', 1920, 1080)
        foreach ($seminarShape in $seminarSlide.Shapes) {
            if ($seminarShape.HasTextFrame -eq -1 -and $seminarShape.TextFrame.HasText -eq -1) {
                $textEvidence += [PSCustomObject]@{
                    Slide = [int]$seminarSlide.SlideIndex
                    Name = $seminarShape.Name
                    Font = $seminarShape.TextFrame.TextRange.Font.Name
                    FontSize = $seminarShape.TextFrame.TextRange.Font.Size
                    Height = $seminarShape.Height
                    BoundHeight = $seminarShape.TextFrame2.TextRange.BoundHeight
                    Text = $seminarShape.TextFrame.TextRange.Text
                }
            }
        }
    }
    $textEvidence | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $ExportDir 'powerpoint_text_audit.json') -Encoding utf8
    Write-Output ('PowerPoint {0}: exported {1} slides.' -f $powerPoint.Version,$seminarDeck.Slides.Count)
} finally {
    if ($seminarDeck) { $seminarDeck.Close() }
    [void][Runtime.InteropServices.Marshal]::ReleaseComObject($powerPoint)
}
