@echo off
cd aws-infrastructure
echo Rebuilding Status Lambda...
sam build StatusFunction
sam deploy --no-confirm-changeset
echo Done!
pause
