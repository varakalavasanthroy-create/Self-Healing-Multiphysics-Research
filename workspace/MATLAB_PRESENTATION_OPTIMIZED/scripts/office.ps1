param([ValidateSet('Template','Export')][string]$Action = 'Export')
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$qa = Join-Path $root 'quality_checks'
$render = Join-Path $root 'rendered_slides'
$null = New-Item -ItemType Directory -Force $qa, $render
$stem = 'MATLAB_Self_Healing_15_Stage_Optimized'
$office = New-Object -ComObject PowerPoint.Application
$deck = $null

try {
    if ($Action -eq 'Template') {
        $deck = $office.Presentations.Add(0)
        $deck.PageSetup.SlideWidth = 960
        $deck.PageSetup.SlideHeight = 540
        $fonts = $deck.SlideMaster.Theme.ThemeFontScheme
        $fonts.MajorFont(1).Name = 'Times New Roman'
        $fonts.MinorFont(1).Name = 'Times New Roman'
        $layouts = @('Title Slide','Title Only','Content with Caption','Two Content','Two Content','Two Content','Two Content','Two Content','Title Only','Title Only','Title Only','Two Content','Content with Caption','Content with Caption','Title Only')
        $available = @{}
        foreach ($layout in $deck.SlideMaster.CustomLayouts) { $available[$layout.Name] = $layout }
        for ($i=0; $i -lt $layouts.Count; $i++) {
            if (-not $available.ContainsKey($layouts[$i])) {
                throw "Office layout missing: $($layouts[$i]). Available: $($available.Keys -join ', ')"
            }
            $null = $deck.Slides.AddSlide($i+1,$available[$layouts[$i]])
        }
        $deck.SaveAs((Join-Path $qa 'office_template.pptx'),24)
        Write-Output 'Created a widescreen Office blank presentation with built-in layouts.'
    } else {
        $deck = $office.Presentations.Open((Join-Path $root "$stem.pptx"),-1,0,0)
        $deck.SaveAs((Join-Path $root "$stem.pdf"),32)
        foreach ($slide in $deck.Slides) {
            $slide.Export((Join-Path $render ('slide-{0:d2}.png' -f [int]$slide.SlideIndex)),'PNG',1920,1080)
        }
        Write-Output "PowerPoint $($office.Version) exported $($deck.Slides.Count) widescreen slides."
    }
} finally {
    if ($deck) { $deck.Close() }
    [void][Runtime.InteropServices.Marshal]::ReleaseComObject($office)
}
