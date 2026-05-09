@echo off
REM YouTube Downloader - Video Merger Script
REM This merges separate .webm and .mp4 files that were downloaded without FFmpeg

echo.
echo ========================================
echo YouTube Playlist Downloader - Video Merger
echo ========================================
echo.

REM Change to backend folder
cd /d "%~dp0backend"

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python first or add it to your system PATH
    pause
    exit /b 1
)

echo Starting merge process...
echo.

REM Run the merge script
python merge_videos.py

echo.
pause
