@echo off
echo ============================================================
echo Deploy Lambda Functions Without Docker
echo ============================================================

echo.
echo Step 1: Cleaning build cache...
if exist aws-infrastructure\.aws-sam (
    rmdir /s /q aws-infrastructure\.aws-sam
    echo Build cache cleaned
) else (
    echo No build cache to clean
)

echo.
echo Step 2: Copying shared modules to processor...
python copy_shared_to_processor.py
if errorlevel 1 (
    echo Failed to copy shared modules
    exit /b 1
)
echo Shared modules copied successfully

echo.
echo Step 3: Building SAM application without Docker...
cd aws-infrastructure
sam build --use-container false
if errorlevel 1 (
    echo Build failed
    cd ..
    exit /b 1
)
echo Build completed successfully

echo.
echo Step 4: Deploying to AWS...
sam deploy --no-confirm-changeset --no-fail-on-empty-changeset
if errorlevel 1 (
    echo Deployment failed
    cd ..
    exit /b 1
)
echo Deployment completed successfully

cd ..

echo.
echo ============================================================
echo Deployment Complete!
echo ============================================================
echo.
echo Next steps:
echo 1. Run: python get_endpoints.py
echo 2. Run: python check_processor_logs.py
echo 3. Test the API with: python test_api.py
