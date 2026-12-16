@echo off
setlocal
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (echo Run SETUP.cmd first. & pause & exit /b 1)
set PYTHONDONTWRITEBYTECODE=1
set PYTHONPATH=%CD%\shared;%CD%\tests
.venv\Scripts\python.exe -B scripts\verify_package.py || goto fail
.venv\Scripts\python.exe -B -m unittest discover -s tests -p test_*.py -v || goto fail
.venv\Scripts\python.exe -B tests\api_smoke.py %* || goto fail
where node >nul 2>nul
if errorlevel 1 (echo Node not installed: optional browser-math host checks skipped.) else (node --test tests\frontend.test.mjs tests\workstation.test.mjs tests\academic.test.mjs || goto fail)
echo Host and quick HTTP checks passed. Independent and browser acceptance still required.
pause
exit /b 0
:fail
echo Verification failed. Preserve runtime-evidence and console logs. See docs\WINDOWS-RECOVERY.md.
pause
exit /b 1
