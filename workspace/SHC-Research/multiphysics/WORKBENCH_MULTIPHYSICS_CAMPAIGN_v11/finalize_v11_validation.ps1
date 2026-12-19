param(
    [Parameter(Mandatory=$true)][string]$NodePath,
    [Parameter(Mandatory=$true)][string]$NodeModulesPath,
    [string]$Supplement
)

$ErrorActionPreference = 'Stop'
$campaign = $PSScriptRoot
$exports = @('UNIFIED_VALIDATION_DATA.json', 'UNIFIED_VALIDATION_V11.xlsx', 'WORKBOOK_VERIFICATION.json')
foreach ($name in $exports) {
    if (Test-Path -LiteralPath (Join-Path $campaign $name)) {
        throw "Refusing to overwrite immutable V11 evidence: $name"
    }
}

$staging = Join-Path ([IO.Path]::GetTempPath()) ('shc-v11-export-' + [guid]::NewGuid().ToString('n'))
New-Item -ItemType Directory -Path $staging | Out-Null
New-Item -ItemType Junction -Path (Join-Path $staging 'node_modules') -Target $NodeModulesPath | Out-Null
Copy-Item -LiteralPath (Join-Path $campaign 'build_validation_workbook_v11.mjs') -Destination $staging

$data = Join-Path $staging $exports[0]
$workbook = Join-Path $staging $exports[1]
$extract = @('-B', (Join-Path $campaign 'build_validation_data_v11.py'), $data, '--copy-preserved')
if ($Supplement) { $extract += @('--supplement', $Supplement) }
rtk proxy py -3.12 @extract
if ($LASTEXITCODE -ne 0) { throw 'V11 evidence data build failed' }

rtk proxy $NodePath (Join-Path $staging 'build_validation_workbook_v11.mjs') $data $workbook (Join-Path $staging 'WORKBOOK_PREVIEWS')
if ($LASTEXITCODE -ne 0) { throw 'V11 spreadsheet build failed' }
$check = rtk proxy py -3.12 -B (Join-Path $campaign 'verify_validation_v11.py') $workbook $data
if ($LASTEXITCODE -ne 0) { throw 'V11 workbook verification failed' }
[IO.File]::WriteAllLines((Join-Path $staging $exports[2]), [string[]]$check, [Text.UTF8Encoding]::new($false))

# Complete verified files only. False is the exclusive File.Copy mode.
foreach ($name in $exports) {
    [IO.File]::Copy((Join-Path $staging $name), (Join-Path $campaign $name), $false)
}
$check
Write-Output "Workbook preview directory: $(Join-Path $staging 'WORKBOOK_PREVIEWS')"
