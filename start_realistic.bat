@echo off
echo ========================================
echo  Shorts Factory - REALISTIC Mode
echo  (Optimized for Windows Laptop)
echo ========================================
echo.

REM Check Docker
docker info >nul 2>&1
if errorlevel 1 (
    echo ERROR: Docker Desktop not running!
    echo Please start Docker Desktop first.
    pause
    exit /b 1
)

REM Get Docker Desktop available resources
echo Checking Docker Desktop resources...
for /f "tokens=*" %%i in ('docker info ^| findstr /i "CPUs"') do echo %%i
for /f "tokens=*" %%i in ('docker info ^| findstr /i "Total Memory"') do echo %%i
echo.

echo RECOMMENDED SETTINGS:
echo   CPUs: 6-8 cores (not all)
echo   Memory: 10-12 GB (leave some for Windows)
echo.

REM Prompt for mode
echo Select mode:
echo   [1] FAST - 2 workers, no AI, ~60 videos/hour
echo   [2] QUALITY - 1 worker with AI, ~15-20 videos/hour
echo   [3] TEST - 1 worker, minimal load
echo.
set /p MODE="Enter mode (1/2/3): "

if "%MODE%"=="1" (
    set WORKERS=2
    set AI=false
    echo.
    echo Starting FAST mode: 2 workers, no AI
) else if "%MODE%"=="2" (
    set WORKERS=1
    set AI=true
    echo.
    echo Starting QUALITY mode: 1 worker with AI
    echo WARNING: This will be slower but include captions
) else (
    set WORKERS=1
    set AI=false
    echo.
    echo Starting TEST mode: 1 worker, minimal
)

echo.
echo Stopping any existing containers...
docker-compose -f docker-compose-realistic.yml down 2>nul

echo.
echo Building images...
docker-compose -f docker-compose-realistic.yml build

echo.
echo Starting system with %WORKERS% worker(s)...
docker-compose -f docker-compose-realistic.yml up -d --scale processor=%WORKERS%

if errorlevel 1 (
    echo.
    echo ERROR: Failed to start!
    pause
    exit /b 1
)

echo.
echo ========================================
echo  System Started Successfully!
echo ========================================
echo.
docker-compose -f docker-compose-realistic.yml ps
echo.
echo Dashboard: http://localhost:5000
echo.
echo PERFORMANCE ESTIMATE:
if "%MODE%"=="1" (
    echo   ~60 videos/hour ^(2 workers, no AI^)
    echo   ~480 videos in 8 hours
) else if "%MODE%"=="2" (
    echo   ~15-20 videos/hour ^(1 worker with AI^)
    echo   ~120-160 videos in 8 hours
) else (
    echo   ~30 videos/hour ^(1 worker, no AI^)
    echo   ~240 videos in 8 hours
)
echo.
echo NOTE: These are REALISTIC estimates for your laptop!
echo.
echo Commands:
echo   View logs:  docker-compose -f docker-compose-realistic.yml logs -f processor
echo   Stop all:   docker-compose -f docker-compose-realistic.yml down
echo.
pause
