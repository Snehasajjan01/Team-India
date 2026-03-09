@echo off
setlocal
cd /d "%~dp0"

echo Cleaning everything...
if exist aws-infrastructure\.aws-sam rmdir /s /q aws-infrastructure\.aws-sam
python copy_shared_to_processor.py

echo Building from scratch...
cd aws-infrastructure
sam build

echo Deploying...
sam deploy --no-confirm-changeset --no-fail-on-empty-changeset

cd ..
echo Done!
