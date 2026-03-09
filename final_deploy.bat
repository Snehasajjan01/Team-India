@echo off
setlocal
cd /d "%~dp0"

echo ============================================================
echo Final Deployment with Docker
echo ============================================================

echo.
echo Step 1: Copy shared modules...
python copy_shared_to_processor.py
if errorlevel 1 exit /b 1

echo.
echo Step 2: Clean build cache...
if exist aws-infrastructure\.aws-sam rmdir /s /q aws-infrastructure\.aws-sam

echo.
echo Step 3: Build with Docker (5-10 minutes)...
cd aws-infrastructure
sam build
if errorlevel 1 (
    echo Build failed!
    cd ..
    exit /b 1
)

echo.
echo Step 4: Deploy to AWS...
sam deploy --no-confirm-changeset --no-fail-on-empty-changeset
if errorlevel 1 (
    echo Deploy failed!
    cd ..
    exit /b 1
)

cd ..

echo.
echo ============================================================
echo SUCCESS! Deployment Complete
echo ============================================================
echo.
echo Now test with:
echo   python purge_queue.py
echo   python test_api.py
