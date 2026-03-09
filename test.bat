@echo off
setlocal
cd /d "%~dp0"

echo Purging queue...
python purge_queue.py

echo.
echo Waiting 5 seconds...
timeout /t 5 /nobreak >nul

echo.
echo Testing API...
python test_api.py
