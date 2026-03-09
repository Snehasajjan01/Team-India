@echo off
echo ============================================================
echo REBUILDING AND DEPLOYING AI BHARAT STACK
echo ============================================================
echo.

cd aws-infrastructure

echo Step 1: Cleaning previous build...
if exist .aws-sam\build rmdir /s /q .aws-sam\build
echo.

echo Step 2: Building with SAM (using Docker)...
sam build --use-container
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ✗ Build failed!
    pause
    exit /b 1
)
echo.

echo Step 3: Deploying to AWS...
sam deploy --no-confirm-changeset
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ✗ Deploy failed!
    pause
    exit /b 1
)
echo.

echo ============================================================
echo ✓ DEPLOYMENT COMPLETE!
echo ============================================================
echo.
echo The Lambda functions have been updated with the latest code.
echo.
echo Next steps:
echo 1. Run: python ..\test_api.py
echo 2. Monitor: python ..\check_processor_logs.py
echo.
pause
