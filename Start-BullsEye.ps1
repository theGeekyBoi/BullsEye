$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$bullseyePython = Join-Path $PSScriptRoot '.venv/Scripts/python.exe'
if (-not (Test-Path -LiteralPath $bullseyePython)) {
    throw 'Create .venv and install requirements-final.txt first; see RUN_FINAL_SYSTEM.md.'
}
& $bullseyePython -m streamlit run dashboard/app.py --browser.gatherUsageStats false
