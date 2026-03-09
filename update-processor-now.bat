@echo off
echo ============================================================
echo QUICK FIX: Updating Processor Lambda with Polly Engine Fix
echo ============================================================

echo.
echo [1/4] Creating deployment package...
cd lambda\processor
if exist processor.zip del processor.zip
powershell -Command "Compress-Archive -Path * -DestinationPath processor.zip -Force"

echo.
echo [2/4] Uploading to AWS Lambda...
aws lambda update-function-code --function-name ai-bharat-processor-prod-781694646599-us-east-1 --zip-file fileb://processor.zip --region us-east-1

echo.
echo [3/4] Waiting for update to complete...
timeout /t 5 /nobreak

echo.
echo [4/4] Cleaning up...
del processor.zip
cd ..\..

echo.
echo ============================================================
echo DEPLOYMENT COMPLETE!
echo ============================================================
echo.
echo Test now:
echo 1. Go to https://d2dceuwk5m1y64.cloudfront.net
echo 2. Select Kannada, Tamil, Telugu, or Malayalam
echo 3. Upload a PDF
echo 4. Processing should complete successfully!
echo.
pause
