# Windows 11: installation, offline launch, diagnostics and recovery (RC2)

Owner-execution procedure, not Windows acceptance evidence. Use trusted local STEP files only; never expose the loopback service publicly. Retain RC1, M01, Native RC4-R1 and the separate OF-D021 patch. Extract RC2 into a new directory. Initial wheel installation requires internet; runtime does not require internet, FreeCAD, Node or paid APIs.

## 1. Confirm the interpreter

Install official CPython 3.13 x86-64 with the Windows Python launcher if necessary. Open PowerShell:

```powershell
py -3.13 -c "import sys,struct,platform; print(sys.version); print(platform.machine(),struct.calcsize('P')*8)"
```

Expect Python 3.13.x and AMD64/x86_64, 64 bits. ARM64 and 32-bit interpreters are outside this pinned target. In File Explorer open the extracted RC2 folder; use Open in Terminal or navigate to it from PowerShell.

## 2. Initial setup

Double-click SETUP.cmd or run `./SETUP.cmd` from PowerShell. It checks the interpreter and release inventory, creates `.venv`, installs pinned Windows wheels, runs pip check and checks imports. Press a key after reviewing the output. Do not substitute random package versions on failure. Windows wheel resolution and execution have not been demonstrated. To capture setup output:

```powershell
New-Item -ItemType Directory -Force runtime-evidence | Out-Null
cmd.exe /c SETUP.cmd 2>&1 | Tee-Object -FilePath runtime-evidence/setup.log
```

Keep extra files outside the release or inside runtime-evidence; package verification rejects unexpected payload files. Do not edit checksums to bypass a failure. Re-extract the authoritative ZIP if source files were modified.

## 3. Offline launch and shutdown

After setup, double-click START.cmd or run `./START.cmd`. When Uvicorn reports it is running, enter `http://127.0.0.1:8765` in Edge or Chrome (not a search engine). Keep the terminal open. After installation, disconnect the network normally to check offline operation. Do not use public tunnels or change firewall settings.

```powershell
cmd.exe /c START.cmd 2>&1 | Tee-Object -FilePath runtime-evidence/server.log
```

Stop the service with Ctrl+C and wait for shutdown messages. If there is a port conflict, close a previously launched ORTHOFORGE terminal first. Inspect with `Get-NetTCPConnection -LocalPort 8765 -State Listen -ErrorAction SilentlyContinue`; use Task Manager to identify the owner and close only a process you recognize as your own ORTHOFORGE service. Do not terminate unrelated processes. Reloading the browser does not shut down the service. If the URL is unreachable, confirm the terminal is running and try `Invoke-WebRequest http://127.0.0.1:8765/ -UseBasicParsing`. Do not share request tokens or sensitive CAD contents.

## 4. Genuine WebGL and browser acceptance

Generate OF-S04; the status should report a current result. Confirm the actual model appears and visibly rotates on drag. Test wheel zoom, Shift-drag pan, solid/wireframe, global front and isometric presets. Toggle hidden geometry, regenerate, inspect four-view SVG and PDF, and confirm that changing settings invalidates old results. Follow docs/ACCEPTANCE.md for the nine workspaces.

For a driver diagnostic, use Developer Tools > Console to inspect errors. Enter this small read-only expression yourself:

```javascript
(() => { const gl = document.createElement('canvas').getContext('webgl'); return gl ? {available:true, version:gl.getParameter(gl.VERSION), renderer:gl.getParameter(gl.RENDERER)} : {available:false}; })()
```

A non-null context is not proof of successful application rendering. Check `edge://gpu` or `chrome://gpu` (Graphics Feature Status, WebGL), and capture actual application canvas, console errors and driver report if useful. Do not disable security policies or force unsafe browser flags. If WebGL fails, engineering SVG/PDF functionality may remain usable; report the preview failure explicitly.

## 5. Verification, logs, clean reinstallation

Stop the service before double-clicking VERIFY.cmd. For the full HTTP traversal run `./VERIFY.cmd --all`. Optional Node is only for JavaScript host tests. Preserve the error, terminal output and runtime-evidence folder, redacting personal paths, tokens and sensitive content. Do not weaken tests or edit release files.

For a clean reinstall, stop the service and close the tab. Extract a fresh copy into a separate directory, or move `.venv` to a backup outside the release before rerunning SETUP.cmd. Do not delete your STEP sources or previous exports or copy the old virtual environment to the new release. For offline relaunch, use START.cmd without rerunning setup. No Native Studio addon files are involved.
