@echo off
REM Force complete redeployment with Lambda cold start

echo ========================================
echo FORCE COMPLETE REDEPLOYMENT
echo ========================================

REM Step 1: Update layer version marker
echo.
echo [1/5] Updating layer version marker...
echo v4-%date%-%time% > layers\fonts\.layer-version
echo [OK] Layer version updated

REM Step 2: Clean build cache
echo.
echo [2/5] Cleaning SAM build cache...
if exist .aws-sam (
    rmdir /s /q .aws-sam
    echo [OK] Build cache cleared
) else (
    echo [OK] No cache to clear
)

REM Step 3: Build with SAM
echo.
echo [3/5] Building with SAM...
cd aws-infrastructure
call sam build
if errorlevel 1 (
    echo [ERROR] SAM build failed
    exit /b 1
)
echo [OK] Build successful

REM Step 4: Deploy to production
echo.
echo [4/5] Deploying to production...
call sam deploy --stack-name ai-bharat-stack-prod --parameter-overrides Environment=prod --capabilities CAPABILITY_IAM --region us-east-1 --no-confirm-changeset --no-fail-on-empty-changeset --resolve-s3
if errorlevel 1 (
    echo [ERROR] SAM deploy failed
    exit /b 1
)
echo [OK] Deployment successful
cd ..

REM Step 5: Force Lambda cold start
echo.
echo [5/5] Forcing Lambda cold start...
aws lambda update-function-configuration --function-name ai-bharat-stack-prod-ProcessorFunction --environment Variables={LAYER_VERSION=v4-%date%-%time%} --region us-east-1
echo [OK] Lambda configuration updated

echo.
echo ========================================
echo DEPLOYMENT COMPLETE!
echo ========================================
echo.
echo Next steps:
echo 1. Upload a NEW PDF at: https://d2dceuwk5m1y64.cloudfront.net
echo 2. Wait 30 seconds for processing
echo 3. Check logs: python check_processor_logs_now.py
echo.
echo The Lambda will do a cold start and load the new fonts layer.
