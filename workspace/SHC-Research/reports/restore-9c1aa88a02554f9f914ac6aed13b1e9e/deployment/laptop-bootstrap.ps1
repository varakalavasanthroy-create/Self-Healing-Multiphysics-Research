param([switch]$InstallDependencies)
$ErrorActionPreference = 'Stop'
# Run on the laptop locally. No networking or startup changes are performed.
if (-not (Get-Command python -ErrorAction SilentlyContinue)) { throw 'Install approved Python 3.12+ first.' }
if (-not (Get-Command matlab -ErrorAction SilentlyContinue)) { throw 'Add the approved MATLAB installation to PATH.' }
if ($InstallDependencies) {
    python -m venv .venv-laptop
    & .\.venv-laptop\Scripts\python.exe -m pip install 'prefect==3.9.1' 'pydantic>=2,<3'
    if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed' }
}
matlab -batch "assert(sum((1:10).^2)==385); disp('SHC MATLAB batch smoke passed')"
if ($LASTEXITCODE -ne 0) { throw 'MATLAB smoke failed' }
