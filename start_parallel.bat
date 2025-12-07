@echo off
echo ========================================
echo  Starting Parallel Worker Factory
echo ========================================
echo.

set /p NUM_WORKERS="How many workers? (1-10, recommended: 3-5): "

if "%NUM_WORKERS%"=="" set NUM_WORKERS=3

echo.
echo Checking if Docker is running...
docker info >nul 2>&1
if errorlevel 1 (
    echo ERROR: Docker Desktop is not running!
    pause
    exit /b 1
)

echo Stopping any existing containers...
docker-compose -f docker-compose-parallel.yml down 2>nul

echo.
echo Building worker image...
docker-compose -f docker-compose-parallel.yml build

echo.
echo Starting %NUM_WORKERS% workers + Redis + Dashboard...
docker-compose -f docker-compose-parallel.yml up -d --scale worker=%NUM_WORKERS%

if errorlevel 1 (
    echo.
    echo ERROR: Failed to start!
    pause
    exit /b 1
)

echo.
echo ========================================
echo  Parallel Factory Started!
echo ========================================
echo.
docker-compose -f docker-compose-parallel.yml ps
echo.
echo 🔄 Redis Queue:  Running
echo 👷 Workers:      %NUM_WORKERS% parallel processors
echo 📊 Dashboard:    http://localhost:5000
echo.
echo Performance:
echo   1 worker  = 1x speed (baseline)
echo   3 workers = 3x speed (recommended)
echo   5 workers = 5x speed (high volume)
echo.
echo Commands:
echo   View logs:    docker-compose -f docker-compose-parallel.yml logs -f worker
echo   Scale:        docker-compose -f docker-compose-parallel.yml up -d --scale worker=5
echo   Stop all:     docker-compose -f docker-compose-parallel.yml down
echo.
pause
