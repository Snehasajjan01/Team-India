#!/usr/bin/env pwsh
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Force Redeploying with Fonts Layer" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

Set-Location aws-infrastructure

Write-Host "`n[1/3] Cleaning build cache..." -ForegroundColor Yellow
Remove-Item -Recurse -Force .aws-sam -ErrorAction SilentlyContinue

Write-Host "`n[2/3] Building..." -ForegroundColor Yellow
sam build

if ($LASTEXITCODE -ne 0) {
    Write-Host "[ERROR] Build failed!" -ForegroundColor Red
    Set-Location ..
    exit 1
}

Write-Host "`n[3/3] Deploying to production..." -ForegroundColor Yellow
sam deploy --config-env prod --no-confirm-changeset --force-upload

if ($LASTEXITCODE -eq 0) {
    Write-Host "`n========================================" -ForegroundColor Green
    Write-Host "Deployment Complete!" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Green
    Write-Host "Fonts layer deployed. Test at:" -ForegroundColor Cyan
    Write-Host "https://d2dceuwk5m1y64.cloudfront.net" -ForegroundColor White
    Set-Location ..
} else {
    Write-Host "[ERROR] Deployment failed!" -ForegroundColor Red
    Set-Location ..
    exit 1
}
