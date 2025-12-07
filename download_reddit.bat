@echo off
echo ========================================
echo  Reddit Video Downloader (Enhanced)
echo ========================================
echo.

REM Using custom user-agent to avoid Reddit blocking
yt-dlp.exe -a urls.txt ^
  -P downloads ^
  --download-archive archive.txt ^
  --user-agent "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36" ^
  --referer "https://www.reddit.com/" ^
  -f "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best"

echo.
echo ========================================
echo  Download Complete!
echo  Check the downloads/ folder
echo ========================================
pause
