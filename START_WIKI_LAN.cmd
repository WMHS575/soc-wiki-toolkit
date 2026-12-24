@echo off
cd /d "%~dp0"
call PYTHON.cmd scripts\serve.py --host 0.0.0.0 --port 8000 --no-browser
pause
