@echo off
echo ========================================
echo  Starting Shorts Factory Daemon
echo ========================================
echo.

echo Checking if Docker is running...
docker info >nul 2>&1
if errorlevel 1 (
    echo ERROR: Docker Desktop is not running!
    echo Please start Docker Desktop first.
    pause
    exit /b 1
)

echo Stopping any existing container...
docker stop shorts-processor 2>nul
docker rm shorts-processor 2>nul

echo.
echo Starting daemon...
docker run -d ^
  --name shorts-processor ^
  --restart unless-stopped ^
  -v "D:\shorts-factory\inbox:/inbox" ^
  -v "D:\shorts-factory\processed:/out" ^
  -v "D:\shorts-factory\archive:/archive" ^
  -v "D:\shorts-factory\thumbnails:/thumbnails" ^
  shorts-processor:latest

if errorlevel 1 (
    echo.
    echo ERROR: Failed to start container!
    pause
    exit /b 1
)

echo.
echo ========================================
echo  Daemon Started Successfully!
echo ========================================
echo.
echo Status:
docker ps --filter "name=shorts-processor"
echo.
echo Watching: D:\shorts-factory\inbox
echo Output:   D:\shorts-factory\processed
echo Archive:  D:\shorts-factory\archive
echo Thumbs:   D:\shorts-factory\thumbnails
echo.
echo Drop videos into inbox folder to process!
echo.
echo Useful commands:
echo   - View logs:    docker logs -f shorts-processor
echo   - Stop daemon:  docker stop shorts-processor
echo   - Start daemon: docker start shorts-processor
echo.
pause
