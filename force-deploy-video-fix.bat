@echo off
echo ========================================
echo FORCE DEPLOYING VIDEO FIX
echo ========================================

cd aws-infrastructure

echo.
echo [1/2] Building...
call sam build

echo.
echo [2/2] Force deploying...
call sam deploy --stack-name ai-bharat-stack-prod --parameter-overrides Environment=prod --capabilities CAPABILITY_IAM --region us-east-1 --no-confirm-changeset --resolve-s3 --force-upload

echo.
echo ========================================
echo DEPLOYED! Test at:
echo https://d2dceuwk5m1y64.cloudfront.net
echo ========================================
