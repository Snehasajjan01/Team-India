@echo off
echo ========================================
echo CLEAN BUILD AND DEPLOY
echo ========================================

cd aws-infrastructure

echo.
echo [1/4] Cleaning build cache...
if exist .aws-sam\build rmdir /s /q .aws-sam\build
if exist .aws-sam\build.toml del /f .aws-sam\build.toml
echo [OK] Cache cleaned

echo.
echo [2/4] Building...
call sam build

echo.
echo [3/4] Deploying...
call sam deploy --stack-name ai-bharat-stack-prod --parameter-overrides Environment=prod --capabilities CAPABILITY_IAM --region us-east-1 --no-confirm-changeset --resolve-s3 --force-upload

echo.
echo [4/4] Waiting for Lambda to update...
timeout /t 10 /nobreak

echo.
echo ========================================
echo DEPLOYED! Test at:
echo https://d2dceuwk5m1y64.cloudfront.net
echo ========================================
