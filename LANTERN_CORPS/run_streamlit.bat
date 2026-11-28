@echo off
title LANTERN CORPS — Streamlit Dashboard
echo =======================================================================
echo  LANTERN CORPS — Streamlit & Folium Interactive Dashboard
echo =======================================================================
cd /d "%~dp0"

if exist ".venv\Scripts\streamlit.exe" (
    ".venv\Scripts\streamlit.exe" run src/dashboard/app.py
) else (
    streamlit run src/dashboard/app.py
)
pause
