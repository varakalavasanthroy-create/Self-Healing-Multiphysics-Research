$ErrorActionPreference='Stop'
$paperRoot=Join-Path $PSScriptRoot 'reports\paper_draft\v20261116_01'
$wordApp=$null
$paperDoc=$null
try {
 $wordApp=New-Object -ComObject Word.Application
 $wordApp.Visible=$false
 $wordApp.DisplayAlerts=0
 $paperDoc=$wordApp.Documents.Open((Join-Path $paperRoot 'DRAFT_RESEARCH_PAPER.docx'),$false,$false)
 $paperDoc.Repaginate()
 $paperPages=$paperDoc.ComputeStatistics(2)
 $paperDoc.ExportAsFixedFormat((Join-Path $paperRoot 'DRAFT_RESEARCH_PAPER.pdf'),17)
 $paperDoc.Save()
 @{renderer='Installed Microsoft Word COM; bundled LibreOffice renderer unavailable';pages=$paperPages;utc=[DateTime]::UtcNow.ToString('o')} | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $paperRoot 'WORD_RENDER_RESULT.json') -Encoding UTF8
 Write-Output "Word PDF exported: $paperPages pages"
} finally {
 if ($null -ne $paperDoc) {$paperDoc.Close(0)}
 if ($null -ne $wordApp) {$wordApp.Quit()}
}
