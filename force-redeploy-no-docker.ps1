# Force redeploy with language configuration fixes (NO DOCKER)
# This script forces SAM to rebuild and redeploy all Lambda functions without Docker

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "FORCE REDEPLOYING LANGUAGE CONFIG FIXES" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Navigate to aws-infrastructure directory
Set-Location aws-infrastructure

# Clean previous build
Write-Host "Cleaning previous build..." -ForegroundColor Yellow
if (Test-Path ".aws-sam") {
    Remove-Item -Recurse -Force .aws-sam
    Write-Host "[OK] Removed .aws-sam directory" -ForegroundColor Green
}

# Build with SAM (without Docker)
Write-Host ""
Write-Host "Building SAM application (without Docker)..." -ForegroundColor Yellow
sam build

if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Red
    Write-Host "BUILD FAILED!" -ForegroundColor Red
    Write-Host "========================================" -ForegroundColor Red
    Set-Location ..
    exit 1
}

Write-Host "[OK] Build successful" -ForegroundColor Green

# Deploy to production
Write-Host ""
Write-Host "Deploying to production..." -ForegroundColor Yellow
sam deploy --config-env prod --no-confirm-changeset

if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Red
    Write-Host "DEPLOYMENT FAILED!" -ForegroundColor Red
    Write-Host "========================================" -ForegroundColor Red
    Set-Location ..
    exit 1
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "DEPLOYMENT SUCCESSFUL!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Language configuration fixes deployed:" -ForegroundColor Cyan
Write-Host "  - Tamil (ta): Aditi voice with hi-IN language code" -ForegroundColor White
Write-Host "  - Telugu (te): Aditi voice with hi-IN language code" -ForegroundColor White
Write-Host "  - Kannada (kn): Aditi voice with hi-IN language code" -ForegroundColor White
Write-Host "  - Malayalam (ml): Aditi voice with hi-IN language code" -ForegroundColor White
Write-Host "  - Marathi (mr): Aditi voice with hi-IN language code" -ForegroundColor White
Write-Host ""
Write-Host "Next step: Run test_multilingual_pipeline.py to verify" -ForegroundColor Yellow

Set-Location ..
