@echo off
echo ============================================================
echo QUICK REDEPLOY - PROCESSOR LAMBDA ONLY
echo ============================================================
echo.

cd aws-infrastructure

echo Rebuilding Processor Lambda...
sam build ProcessorFunction --use-container
if %ERRORLEVEL% NEQ 0 (
    echo ✗ Build failed!
    pause
    exit /b 1
)
echo.

echo Deploying Processor Lambda...
sam deploy --no-confirm-changeset
if %ERRORLEVEL% NEQ 0 (
    echo ✗ Deploy failed!
    pause
    exit /b 1
)
echo.

echo ============================================================
echo ✓ PROCESSOR LAMBDA UPDATED!
echo ============================================================
echo.
echo Ready to test. Run: python ..\test_api.py
echo.
pause
