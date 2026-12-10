@echo off
setlocal
cd /d "%~dp0"
where node >nul 2>nul
if not errorlevel 1 (
  node "%~dp0start.js" %*
  goto end
)
set "ELECTRON_RUN_AS_NODE=1"
if exist "%LOCALAPPDATA%\Programs\Microsoft VS Code\Code.exe" (
  "%LOCALAPPDATA%\Programs\Microsoft VS Code\Code.exe" "%~dp0start.js" %*
  goto end
)
if exist "%ProgramFiles%\Microsoft VS Code\Code.exe" (
  "%ProgramFiles%\Microsoft VS Code\Code.exe" "%~dp0start.js" %*
  goto end
)
echo No Node.js or standard VS Code installation found.
echo Install Node.js, then double-click start.bat again.
:end
if errorlevel 1 pause
endlocal
