@echo off
title LANTERN CORPS ? Single Runner
echo =======================================================================
echo  LANTERN CORPS - Crime Hotspot & Patrol Route Optimizer
echo =======================================================================
cd /d "%~dp0"

if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" run.py
) else (
    python run.py
)
pause
