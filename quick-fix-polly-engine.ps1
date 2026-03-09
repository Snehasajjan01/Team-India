#!/usr/bin/env pwsh
# Quick fix for Polly engine issue - Update Processor Lambda only

$ErrorActionPreference = "Stop"

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "QUICK FIX: Updating Processor Lambda with Polly Engine Fix" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan

# Create temporary directory
$tempDir = "temp_lambda_update"
if (Test-Path $tempDir) {
    Remove-Item -Recurse -Force $tempDir
}
New-Item -ItemType Directory -Path $tempDir | Out-Null

Write-Host "`n[1/4] Copying Processor Lambda code..." -ForegroundColor Yellow
Copy-Item -Recurse lambda/processor/* $tempDir/

Write-Host "`n[2/4] Creating deployment package..." -ForegroundColor Yellow
Set-Location $tempDir
Compress-Archive -Path * -DestinationPath ../processor-update.zip -Force
Set-Location ..

Write-Host "`n[3/4] Uploading to AWS Lambda..." -ForegroundColor Yellow
aws lambda update-function-code `
    --function-name ai-bharat-stack-prod-ProcessorFunction-sFqJXxqxqxqx `
    --zip-file fileb://processor-update.zip `
    --region us-east-1

Write-Host "`n[4/4] Cleaning up..." -ForegroundColor Yellow
Remove-Item -Recurse -Force $tempDir
Remove-Item -Force processor-update.zip

Write-Host "`n============================================================" -ForegroundColor Cyan
Write-Host "✓ DEPLOYMENT COMPLETE!" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "`nThe Processor Lambda has been updated with the Polly engine fix." -ForegroundColor White
Write-Host "`nTest now:" -ForegroundColor Yellow
Write-Host "1. Go to https://d2dceuwk5m1y64.cloudfront.net" -ForegroundColor White
Write-Host "2. Select Kannada, Tamil, Telugu, or Malayalam" -ForegroundColor White
Write-Host "3. Upload a PDF" -ForegroundColor White
Write-Host "4. Processing should complete successfully!" -ForegroundColor White
Write-Host "`n============================================================" -ForegroundColor Cyan
