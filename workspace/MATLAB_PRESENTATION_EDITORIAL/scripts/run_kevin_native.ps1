param([switch]$Single)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$review = Join-Path $root 'editorial_runs'
$tools = Join-Path $root 'tool_review'
$model = Join-Path $tools 'kevin_base_model'
$weights = Join-Path $model 'model.safetensors'
$expected = '48A7ECF7042ED2BE8DE55F9DB624EF25848874A516E4080D29B0DB35F4EC2A2C'
$hash = [Security.Cryptography.SHA256]::Create()
$stream = [IO.File]::OpenRead($weights)
try {
    $actual = [BitConverter]::ToString($hash.ComputeHash($stream)).Replace('-', '')
} finally {
    $stream.Dispose()
    $hash.Dispose()
}
if ($actual -ne $expected) {
    throw 'The Gemma weights do not match the pinned model.'
}
$inputFile = Join-Path $review 'kevin_native_input.txt'
$outputFile = Join-Path $review 'kevin_native_output.txt'
$stateFile = Join-Path $review 'kevin_native_choices.json'
$inputs = ConvertFrom-Json ([IO.File]::ReadAllText((Join-Path $PSScriptRoot 'editorial_inputs.json')))
$line = ($inputs | Where-Object { $_.id -eq 's05_tip' }).before
if ([string]::IsNullOrWhiteSpace($line)) { throw 'The expected slide caption is missing.' }
[IO.File]::WriteAllText($inputFile, $line, [Text.UTF8Encoding]::new($false))
$env:HF_HUB_OFFLINE = '1'
$env:HF_HUB_DISABLE_TELEMETRY = '1'
$env:TRANSFORMERS_OFFLINE = '1'
$env:PYTHONUTF8 = '1'
$env:OMP_NUM_THREADS = '6'
$python = Join-Path $tools 'kevin_env/Scripts/python.exe'
if ($Single) {
    & $python (Join-Path $PSScriptRoot 'run_kevin_windows.py') --single $inputFile `
        (Join-Path $review 'kevin_native_single.json') $model
    exit $LASTEXITCODE
}
& $python (Join-Path $PSScriptRoot 'run_kevin_windows.py') --model $model `
    --adapter (Join-Path $tools 'kevin0818-lxd/adapter') --input $inputFile --output $outputFile `
    --state $stateFile --generation-mode direct --temperature .25 --max-tokens 48 --auto 1
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
if (!(Test-Path -LiteralPath $outputFile) -or
    [string]::IsNullOrWhiteSpace([IO.File]::ReadAllText($outputFile))) {
    throw 'The repository did not write its proposed sentence.'
}
