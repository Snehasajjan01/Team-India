#!/usr/bin/env pwsh

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "DEPLOYING VIDEO FIX" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

Set-Location aws-infrastructure

Write-Host "`n[1/2] Building..." -ForegroundColor Yellow
sam build

Write-Host "`n[2/2] Deploying..." -ForegroundColor Yellow
sam deploy --stack-name ai-bharat-stack-prod --parameter-overrides Environment=prod --capabilities CAPABILITY_IAM --region us-east-1 --no-confirm-changeset --resolve-s3

Write-Host "`n========================================" -ForegroundColor Green
Write-Host "DEPLOYED! Test at:" -ForegroundColor Green
Write-Host "https://d2dceuwk5m1y64.cloudfront.net" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Green
