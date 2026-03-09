#!/usr/bin/env pwsh
# Force fonts layer update by touching a file and redeploying

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Force Fonts Layer Update" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Step 1: Touch a file to force layer rebuild
Write-Host "[1/4] Forcing layer content change..." -ForegroundColor Yellow
$timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
Set-Content -Path "layers/fonts/.layer-version" -Value "Updated: $timestamp"
Write-Host "[OK] Layer version file updated" -ForegroundColor Green

# Step 2: Clean SAM build cache
Write-Host ""
Write-Host "[2/4] Cleaning SAM build cache..." -ForegroundColor Yellow
if (Test-Path "aws-infrastructure/.aws-sam") {
    Remove-Item -Recurse -Force "aws-infrastructure/.aws-sam"
    Write-Host "[OK] Build cache cleared" -ForegroundColor Green
} else {
    Write-Host "[OK] No build cache to clear" -ForegroundColor Green
}

# Step 3: Build
Write-Host ""
Write-Host "[3/4] Building with SAM..." -ForegroundColor Yellow
Push-Location aws-infrastructure
sam build
$buildResult = $LASTEXITCODE
Pop-Location

if ($buildResult -ne 0) {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Red
    Write-Host "[ERROR] Build failed!" -ForegroundColor Red
    Write-Host "========================================" -ForegroundColor Red
    exit 1
}

Write-Host "[OK] Build successful" -ForegroundColor Green

# Step 4: Deploy
Write-Host ""
Write-Host "[4/4] Deploying to production..." -ForegroundColor Yellow
Push-Location aws-infrastructure
sam deploy --config-env prod --no-confirm-changeset
$deployResult = $LASTEXITCODE
Pop-Location

Write-Host ""
if ($deployResult -eq 0) {
    Write-Host "========================================" -ForegroundColor Green
    Write-Host "Fonts Layer Updated Successfully!" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "Next steps:" -ForegroundColor Cyan
    Write-Host "1. Test upload at: https://d2dceuwk5m1y64.cloudfront.net" -ForegroundColor White
    Write-Host "2. Check logs: ./check-production-processing.ps1" -ForegroundColor White
} else {
    Write-Host "========================================" -ForegroundColor Red
    Write-Host "[ERROR] Deployment failed!" -ForegroundColor Red
    Write-Host "========================================" -ForegroundColor Red
    exit 1
}
