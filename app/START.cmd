@echo off
setlocal
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (echo Run SETUP.cmd first. & pause & exit /b 1)
.venv\Scripts\python.exe -B scripts\verify_package.py || goto fail
set PYTHONDONTWRITEBYTECODE=1
echo Open http://127.0.0.1:8765 in your browser. Keep this window open.
.venv\Scripts\python.exe scripts\start.py
if errorlevel 1 goto fail
exit /b 0
:fail
echo ORTHOFORGE did not start successfully. Inspect the console output. See docs\WINDOWS-RECOVERY.md.
pause
exit /b 1
