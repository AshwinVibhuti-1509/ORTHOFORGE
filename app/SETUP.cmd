@echo off
setlocal
cd /d "%~dp0"
py -3.13 -I -S -c "import sys,struct,platform; print(sys.version,platform.machine(),struct.calcsize('P')*8); sys.exit(0 if sys.version_info[:2]==(3,13) and struct.calcsize('P')==8 and platform.machine().lower() in ('amd64','x86_64') else 1)" || goto fail
py -3.13 -B scripts\verify_package.py || goto fail
py -3.13 -m venv .venv || goto fail
.venv\Scripts\python.exe -m pip install --only-binary=:all: -r requirements-win32.lock.txt || goto fail
.venv\Scripts\python.exe -m pip check || goto fail
.venv\Scripts\python.exe -c "import cadquery,OCP,fastapi,uvicorn,reportlab,pypdf; print('Runtime imports OK')" || goto fail
echo Setup complete. Run START.cmd. No Node or FreeCAD required.
pause
exit /b 0
:fail
echo Setup failed. Preserve the console error. Confirm x86-64 Python 3.13 and internet access. See docs\WINDOWS-RECOVERY.md.
pause
exit /b 1
