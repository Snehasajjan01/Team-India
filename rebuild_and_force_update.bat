@echo off
echo ============================================================
echo REBUILD AND FORCE UPDATE PROCESSOR
echo ============================================================
echo.

cd aws-infrastructure

echo Step 1: Clean old build...
if exist .aws-sam\build\ProcessorFunction rmdir /s /q .aws-sam\build\ProcessorFunction
echo.

echo Step 2: Rebuild Processor with Docker...
sam build ProcessorFunction --use-container
if %ERRORLEVEL% NEQ 0 (
    echo ✗ Build failed!
    pause
    exit /b 1
)
echo.

cd ..

echo Step 3: Force update Lambda...
python force_update_lambda.py
if %ERRORLEVEL% NEQ 0 (
    echo ✗ Update failed!
    pause
    exit /b 1
)
echo.

echo ============================================================
echo ✓ COMPLETE!
echo ============================================================
echo.
echo Wait 10 seconds, then test: python test_api.py
echo.
pause
