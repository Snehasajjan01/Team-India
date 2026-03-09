#!/usr/bin/env pwsh

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "UPDATING PROCESSOR FUNCTION CODE" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

$functionName = "ai-bharat-processor-prod-781694646599-us-east-1"
$buildPath = "aws-infrastructure/.aws-sam/build/ProcessorFunction"

Write-Host "`n[1/3] Creating deployment package..." -ForegroundColor Yellow
Set-Location $buildPath
Compress-Archive -Path * -DestinationPath ../processor.zip -Force
Set-Location ../../..

Write-Host "[OK] Package created" -ForegroundColor Green

Write-Host "`n[2/3] Updating Lambda function code..." -ForegroundColor Yellow
aws lambda update-function-code `
    --function-name $functionName `
    --zip-file fileb://aws-infrastructure/.aws-sam/build/processor.zip `
    --region us-east-1

Write-Host "[OK] Code updated" -ForegroundColor Green

Write-Host "`n[3/3] Waiting for update to complete..." -ForegroundColor Yellow
Start-Sleep -Seconds 10

Write-Host "`n========================================" -ForegroundColor Green
Write-Host "PROCESSOR FUNCTION UPDATED!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host "`nTest at: https://d2dceuwk5m1y64.cloudfront.net" -ForegroundColor Cyan
