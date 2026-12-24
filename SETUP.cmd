@echo off
cd /d "%~dp0"
call PYTHON.cmd scripts\doctor.py --save
if errorlevel 1 (
  echo Check output\doctor.json for missing tools or runtime errors.
) else (
  echo Ready. Open this folder in your AI app and read AI_START_HERE.md.
)
pause
