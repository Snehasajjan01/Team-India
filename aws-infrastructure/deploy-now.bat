@echo off
echo Deploying SAM stack...
sam deploy --config-env dev --resolve-s3
echo Done!
pause
