@echo off
setlocal
cd /d "%~dp0"

echo Copying shared modules...
python copy_shared_to_processor.py

echo Building...
cd aws-infrastructure
sam build --cached

echo Deploying...
sam deploy --no-confirm-changeset --no-fail-on-empty-changeset

cd ..
echo Done! Test with: python test_api.py
