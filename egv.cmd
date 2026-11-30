@echo off
setlocal
for %%I in ("%~dp0.") do set "EGV_DIR=%%~fI"
if not defined EGV_HOME set "EGV_HOME=%EGV_DIR%"

where uv >nul 2>nul
if %ERRORLEVEL%==0 (
  uv run --no-project python "%EGV_DIR%\scripts\egv.py" %*
  exit /b %ERRORLEVEL%
)

where python3 >nul 2>nul
if %ERRORLEVEL%==0 (
  python3 "%EGV_DIR%\scripts\egv.py" %*
  exit /b %ERRORLEVEL%
)

where python >nul 2>nul
if %ERRORLEVEL%==0 (
  python "%EGV_DIR%\scripts\egv.py" %*
  exit /b %ERRORLEVEL%
)

echo Error: uv or Python 3.10+ not found. Please install uv or Python first. 1>&2
exit /b 1
