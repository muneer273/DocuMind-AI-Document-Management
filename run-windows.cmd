@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  where py >nul 2>&1
  if errorlevel 1 (
    python -m venv .venv
  ) else (
    py -3 -m venv .venv
  )
  if errorlevel 1 (
    echo Install Python 3.12 and try again.
    pause
    exit /b 1
  )
)
".venv\Scripts\python.exe" -c "import fastapi,uvicorn,pypdf,docx,multipart" >nul 2>&1
if errorlevel 1 (
  ".venv\Scripts\python.exe" -m pip install -r requirements.txt
  if errorlevel 1 (
    echo Installation failed. Check internet connection and Python version.
    pause
    exit /b 1
  )
)
if not exist "client\dist\index.html" (
  call npm --prefix client ci
  if errorlevel 1 (
    echo Install Node.js 24 and try again.
    pause
    exit /b 1
  )
  call npm --prefix client run build
  if errorlevel 1 (
    pause
    exit /b 1
  )
)
echo Open http://localhost:5098 when server startup completes.
echo Keep this window open. Press Ctrl+C to stop.
".venv\Scripts\python.exe" run.py
pause
