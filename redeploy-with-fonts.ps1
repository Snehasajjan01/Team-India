#!/usr/bin/env pwsh
# Redeploy backend with fonts layer

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Redeploying Backend with Fonts Layer" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

# Change to aws-infrastructure directory
Set-Location aws-infrastructure

Write-Host "`n[1/2] Building with SAM (without Docker)..." -ForegroundColor Yellow
sam build

if ($LASTEXITCODE -ne 0) {
    Write-Host "[ERROR] Build failed!" -ForegroundColor Red
    Set-Location ..
    exit 1
}

Write-Host "`n[2/2] Deploying to production..." -ForegroundColor Yellow
sam deploy --config-env prod --no-confirm-changeset

if ($LASTEXITCODE -eq 0) {
    Write-Host "`n========================================" -ForegroundColor Green
    Write-Host "Deployment Complete!" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Green
    Write-Host "The fonts layer has been deployed." -ForegroundColor Cyan
    Write-Host "Try uploading a PDF again at:" -ForegroundColor Cyan
    Write-Host "https://d2dceuwk5m1y64.cloudfront.net" -ForegroundColor White
    Set-Location ..
} else {
    Write-Host "[ERROR] Deployment failed!" -ForegroundColor Red
    Set-Location ..
    exit 1
}
