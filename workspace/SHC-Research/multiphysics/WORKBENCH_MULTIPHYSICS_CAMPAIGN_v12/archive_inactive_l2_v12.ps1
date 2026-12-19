param([switch]$Relocate)
$ErrorActionPreference = 'Stop'
$campaign = $PSScriptRoot
$root = [IO.Path]::GetFullPath((Join-Path $campaign '../..'))
$parent = [IO.Path]::GetFullPath((Join-Path $root 'multiphysics/v20261115_02/runs/G01_C01_M1'))
$source = Join-Path $parent 'L2_A01'
$hold = Join-Path $parent '.L2_A01_archive_hold_v12'
$archive = [IO.Path]::GetFullPath('D:\SHC-Research-Backups\V12_COLD_STORAGE')
$backup = Join-Path $archive 'L2_A01'
$receipt = Join-Path $campaign 'L2_A01_STORAGE_ARCHIVE.json'

function Digest([string]$File) {
    $stream = [IO.File]::OpenRead($File)
    $sha = [Security.Cryptography.SHA256]::Create()
    try { [BitConverter]::ToString($sha.ComputeHash($stream)).Replace('-', '').ToLowerInvariant() }
    finally { $sha.Dispose(); $stream.Dispose() }
}

function Check-SourcePath([string]$Expected) {
    $item = Get-Item -LiteralPath $Expected -Force
    if ($item.FullName -ne $Expected -or $item.Parent.FullName -ne $parent -or
        ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)) { throw "Unexpected folder: $Expected" }
    $files = @(Get-ChildItem -LiteralPath $item.FullName -Force)
    if ($files.Count -ne 24 -or @($files | Where-Object {
        $_.PSIsContainer -or ($_.Attributes -band [IO.FileAttributes]::ReparsePoint)
    }).Count -ne 0) { throw "Unexpected files in $Expected" }
    $files
}

$attempt = Get-Content -Raw -LiteralPath (Join-Path $source 'execution.json') | ConvertFrom-Json
if ($attempt.status -ne 'UNKNOWN_OUTCOME') { throw 'Only the recorded inactive unfinished attempt is eligible' }
if (Test-Path -LiteralPath $hold) { throw 'Unresolved prior archival hold' }
if ((Get-Item -LiteralPath 'D:\SHC-Research-Backups').Attributes -band [IO.FileAttributes]::ReparsePoint) {
    throw 'Unexpected D: archive root reparse point'
}
$lock = [IO.File]::Open((Join-Path $root 'logs/heavy-solver.lock'), [IO.FileMode]::OpenOrCreate,
    [IO.FileAccess]::ReadWrite, [IO.FileShare]::ReadWrite)
try {
    $lock.Lock(0, 1)
    $active = @(Get-Process | Where-Object ProcessName -Match '^(ANSYS(\d|$)|mapdl|fluent|cx2610|fl2610|cortex|matlab)')
    if ($active.Count) { throw 'Competing engineering process is active' }
    $original = @(Check-SourcePath $source)
    $bytes = ($original | Measure-Object -Property Length -Sum).Sum
    if ($bytes -lt 20GB -or [IO.DriveInfo]::new('D').AvailableFreeSpace -lt $bytes + 25GB) {
        throw 'Unexpected archive source size or insufficient D: space'
    }
    if (!$Relocate) {
        [pscustomobject]@{ Source=$source; Destination=$backup; GiB=$bytes/1GB; FileCount=$original.Count; Attempt=$attempt.status }
        return
    }
    if ((Test-Path -LiteralPath $archive) -or (Test-Path -LiteralPath $receipt)) { throw 'Archival evidence already exists' }
    New-Item -ItemType Directory -Path $backup | Out-Null
    $freeBefore = [IO.DriveInfo]::new('C').AvailableFreeSpace
    & robocopy $source $backup /COPY:DAT /DCOPY:DAT /XJ /BYTES /R:0 /W:0 /NP /NDL /NFL
    if ($LASTEXITCODE -ge 8) { throw "Archival copy failed, source was preserved" }
    if (@(Get-ChildItem -LiteralPath $backup -Force).Count -ne $original.Count) { throw 'Destination file count mismatch' }
    $files = foreach ($file in $original) {
        $dest = Get-Item -LiteralPath (Join-Path $backup $file.Name) -Force
        $file.Refresh()
        if ($file.Length -ne $dest.Length) { throw "Length mismatch for $($file.Name)" }
        $sourceHash = Digest $file.FullName
        if ($sourceHash -ne (Digest $dest.FullName)) { throw "SHA-256 mismatch for $($file.Name)" }
        [ordered]@{ name=$file.Name; bytes=$file.Length; sha256=$sourceHash }
    }
    $verified = [ordered]@{
        action='RELOCATED_INACTIVE_SOLVER_ATTEMPT_WITH_PATH_PRESERVED'
        verified_utc=[DateTime]::UtcNow.ToString('o')
        original_path=$source
        archive_path=$backup
        original_attempt_status=$attempt.status
        logical_bytes=$bytes
        files=@($files)
        file_count=$original.Count
        free_C_before_bytes=$freeBefore
    }
    [IO.File]::WriteAllText((Join-Path $archive 'VERIFIED_COPY_MANIFEST.json'),
        ($verified | ConvertTo-Json -Depth 6), [Text.UTF8Encoding]::new($false))

    Rename-Item -LiteralPath $source -NewName ([IO.Path]::GetFileName($hold))
    try {
        New-Item -ItemType Junction -Path $source -Target $backup | Out-Null
        $junction = Get-Item -LiteralPath $source -Force
        if ($junction.LinkType -ne 'Junction' -or [IO.Path]::GetFullPath(@($junction.Target)[0]) -ne $backup) {
            throw 'Expected D: junction missing'
        }
        $outcomePath = Join-Path $source 'execution.json'
        $oldInputPath = Join-Path $source 'model.inp'
        foreach ($path in @($outcomePath,$oldInputPath)) {
            $expected = ($files | Where-Object name -EQ ([IO.Path]::GetFileName($path))).sha256
            if ((Digest $path) -ne $expected) { throw "Original path could not read verified bytes: $path" }
        }
    } catch {
        if (Test-Path -LiteralPath $source) {
            if ((Get-Item -LiteralPath $source -Force).LinkType -ne 'Junction') { throw }
            [IO.Directory]::Delete($source)
        }
        Rename-Item -LiteralPath $hold -NewName 'L2_A01'
        throw
    }
    # The held data have a byte-identical verified archive behind the original path.
    $held = @(Check-SourcePath $hold)
    foreach ($file in $held) {
        $expected = $files | Where-Object name -EQ $file.Name
        if (!$expected -or $file.Length -ne $expected.bytes) { throw "Changed held file: $($file.Name)" }
    }
    foreach ($file in $held) { Remove-Item -LiteralPath $file.FullName }
    [IO.Directory]::Delete($hold)
    $verified.free_C_after_bytes = [IO.DriveInfo]::new('C').AvailableFreeSpace
    $verified.released_C_bytes = $verified.free_C_after_bytes - $freeBefore
    $verified.junction_verified = $true
    $json = $verified | ConvertTo-Json -Depth 6
    [IO.File]::WriteAllText($receipt, $json, [Text.UTF8Encoding]::new($false))
    [pscustomobject]@{ Archive=$backup; PreservedFiles=$original.Count; GiBReleased=$verified.released_C_bytes/1GB;
        FreeCGiB=$verified.free_C_after_bytes/1GB; PreservedOriginalPath=$source }
} finally {
    $lock.Dispose()
}
