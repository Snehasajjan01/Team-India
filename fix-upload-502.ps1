#!/usr/bin/env pwsh

Write-Host "=== Fixing Upload Lambda 502 Error ===" -ForegroundColor Cyan

# Navigate to infrastructure directory
Set-Location aws-infrastructure

Write-Host "`n1. Building SAM application..." -ForegroundColor Yellow
sam build --use-container $false

if ($LASTEXITCODE -ne 0) {
    Write-Host "Build failed!" -ForegroundColor Red
    exit 1
}

Write-Host "`n2. Deploying to production..." -ForegroundColor Yellow
sam deploy --config-env prod --no-confirm-changeset

if ($LASTEXITCODE -ne 0) {
    Write-Host "Deployment failed!" -ForegroundColor Red
    exit 1
}

Write-Host "`n=== Deployment Complete ===" -ForegroundColor Green
Write-Host "Testing the upload endpoint..." -ForegroundColor Yellow

# Test the endpoint
Set-Location ..
python -c "import requests; r = requests.get('https://agj0k8u5sj.execute-api.us-east-1.amazonaws.com/prod/upload', params={'language': 'kn', 'filename': 'test.pdf'}); print(f'Status: {r.status_code}'); print(f'Response: {r.text[:200]}')"

Write-Host "`n=== Fix Complete ===" -ForegroundColor Cyan
