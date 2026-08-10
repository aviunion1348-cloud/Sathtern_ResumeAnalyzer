# ResumeLens one-click PowerShell launcher.
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
if (Get-Command py -ErrorAction SilentlyContinue) { $PythonCommand='py'; $PythonPrefix=@('-3') }
elseif (Get-Command python -ErrorAction SilentlyContinue) { $PythonCommand='python'; $PythonPrefix=@() }
else { Write-Host 'Install Python 3.9+ from https://www.python.org/downloads/windows/ and enable Add Python to PATH.' -ForegroundColor Yellow; Read-Host 'Press Enter'; exit 1 }
& $PythonCommand @PythonPrefix -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 9) else 1)"
if ($LASTEXITCODE -ne 0) { Write-Host 'Python 3.9+ is required. Install it from https://www.python.org/downloads/windows/.' -ForegroundColor Yellow; Read-Host 'Press Enter'; exit 1 }
if (-not (Test-Path '.venv\Scripts\python.exe')) {
    Write-Host 'Creating isolated environment...'; & $PythonCommand @PythonPrefix -m venv .venv
    if ($LASTEXITCODE -ne 0) { Write-Host 'Could not create .venv. Check permissions.' -ForegroundColor Red; Read-Host 'Press Enter'; exit 1 }
}
& .\.venv\Scripts\python.exe -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) { Write-Host 'pip upgrade failed; using existing pip.' -ForegroundColor Yellow }
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { Write-Host 'Retrying installation once...'; & .\.venv\Scripts\python.exe -m pip install -r requirements.txt }
if ($LASTEXITCODE -ne 0) { Write-Host 'pip failed. Check connection, proxy, or antivirus, then retry.' -ForegroundColor Red; Read-Host 'Press Enter'; exit 1 }
& .\.venv\Scripts\python.exe run.py
