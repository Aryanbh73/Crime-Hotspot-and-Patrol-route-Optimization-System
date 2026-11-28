# LANTERN CORPS — Unified Single-Command Runner for PowerShell
Set-Location -Path $PSScriptRoot

if (Test-Path ".\.venv\Scripts\python.exe") {
    & ".\.venv\Scripts\python.exe" run.py
} else {
    python run.py
}
