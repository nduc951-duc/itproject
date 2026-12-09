@echo off
setlocal
set "PYTHONUTF8=1"
"%~dp0.venv\Scripts\python.exe" "%~dp0scripts\hoi_dap.py" %*
if errorlevel 1 (
  if not defined RAG_NONINTERACTIVE pause
  exit /b 1
)
