@echo off
echo ========================================
echo  RUN SHORTS FACTORY - FULL PIPELINE
echo ========================================
echo.

echo Step 1: Make sure you have added URLs to urls.txt
echo Step 2: This will download videos and process them
echo.
pause

echo.
echo Downloading videos from Reddit...
echo ========================================
call download_reddit.bat

echo.
echo.
echo Processing videos into Shorts...
echo ========================================
python pipeline.py

echo.
echo ========================================
echo  All Done! Check the processed/ folder
echo ========================================
pause
