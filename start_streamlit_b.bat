@echo off
chcp 65001 >nul
cd /d "%~dp0"
set "FFMPEG_BIN=C:\Users\hwang\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin"
set "PATH=%FFMPEG_BIN%;%PATH%"
python -c "import streamlit" >nul 2>&1
if errorlevel 1 (
  echo [INFO] Streamlit failed to import (missing package or starlette version mismatch on Python 3.14).
  echo Run: pip install -U starlette streamlit
  pause
  exit /b 1
)
echo Starting Hwang Motion Studio - Plan B Streamlit App (Port 3411)...
python -m streamlit run motion_studio/streamlit_app.py --server.port 3411 --server.address 127.0.0.1
pause
