@echo off
echo ========================================
echo  Docker Shorts Factory - Build Script
echo ========================================
echo.

echo Checking if Docker is running...
docker info >nul 2>&1
if errorlevel 1 (
    echo.
    echo ERROR: Docker Desktop is not running!
    echo.
    echo Please:
    echo 1. Start Docker Desktop
    echo 2. Wait for it to fully start
    echo 3. Run this script again
    echo.
    pause
    exit /b 1
)

echo Docker is running!
echo.
echo Building Docker image...
echo This may take 2-5 minutes on first build...
echo.

docker build -t shorts-processor:latest .

if errorlevel 1 (
    echo.
    echo ERROR: Build failed!
    pause
    exit /b 1
)

echo.
echo ========================================
echo  Build SUCCESS!
echo ========================================
echo.
echo Next step: Run start_daemon.bat
echo.
pause
