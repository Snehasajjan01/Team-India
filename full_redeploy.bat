@echo off
echo ============================================================
echo FULL STACK REDEPLOY
echo ============================================================
echo.

cd aws-infrastructure

echo Cleaning old build...
if exist .aws-sam\build rmdir /s /q .aws-sam\build
echo.

echo Building all functions with Docker...
sam build --use-container
if %ERRORLEVEL% NEQ 0 (
    echo ✗ Build failed!
    pause
    exit /b 1
)
echo.

echo Deploying to AWS...
sam deploy --no-confirm-changeset
if %ERRORLEVEL% NEQ 0 (
    echo ✗ Deploy failed!
    pause
    exit /b 1
)
echo.

echo ============================================================
echo ✓ DEPLOYMENT COMPLETE!
echo ============================================================
echo.
echo Wait 10 seconds, then test: python ..\test_api.py
echo.
pause
