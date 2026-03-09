@echo off
setlocal
cd /d "%~dp0"

echo ============================================================
echo Build and Deploy with Docker
echo ============================================================

echo.
echo Step 1: Copying shared modules...
python copy_shared_to_processor.py
if errorlevel 1 (
    echo Failed to copy shared modules
    exit /b 1
)

echo.
echo Step 2: Building with SAM (this may take 5-10 minutes)...
cd aws-infrastructure
sam build
if errorlevel 1 (
    echo Build failed
    cd ..
    exit /b 1
)

echo.
echo Step 3: Deploying to AWS...
sam deploy --no-confirm-changeset --no-fail-on-empty-changeset
if errorlevel 1 (
    echo Deployment failed
    cd ..
    exit /b 1
)

cd ..

echo.
echo ============================================================
echo Deployment Complete!
echo ============================================================
echo.
echo Next steps:
echo 1. Wait 10-15 seconds for Lambda to update
echo 2. Purge the queue: python purge_queue.py
echo 3. Test the API: python test_api.py
