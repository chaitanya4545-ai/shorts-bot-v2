@echo off
echo ========================================
echo  Starting Shorts Factory with Dashboard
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

echo Stopping any existing containers...
docker-compose down 2>nul

echo.
echo Building and starting all services...
docker-compose up -d --build

if errorlevel 1 (
    echo.
    echo ERROR: Failed to start services!
    pause
    exit /b 1
)

echo.
echo ========================================
echo  Services Started!
echo ========================================
echo.
docker-compose ps
echo.
echo 🎬 Processor:  Running (watching inbox)
echo 📊 Dashboard:  http://localhost:5000
echo.
echo Folders:
echo   Inbox:      D:\shorts-factory\inbox
echo   Processed:  D:\shorts-factory\processed
echo   Archive:    D:\shorts-factory\archive
echo   Thumbnails: D:\shorts-factory\thumbnails
echo.
echo Commands:
echo   View logs:  docker-compose logs -f
echo   Stop all:   docker-compose down
echo   Restart:    docker-compose restart
echo.
pause
