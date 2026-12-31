@echo off
chcp 65001 >nul
cd /d "%~dp0"
set "FFMPEG_BIN=C:\Users\hwang\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin"
set "PATH=%FFMPEG_BIN%;%PATH%"
echo Starting Hwang Motion Studio (Plan A - Full Studio)...
echo Open http://127.0.0.1:3410/ in your browser.
start "" "http://127.0.0.1:3410/"
python -m motion_studio.server --port 3410
pause
