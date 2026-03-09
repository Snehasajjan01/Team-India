Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "Force Rebuild and Redeploy Lambda Layer" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan

Set-Location "aws-infrastructure"

Write-Host ""
Write-Host "Step 1: Cleaning build cache..." -ForegroundColor Yellow

if (Test-Path ".aws-sam/build") {
    Remove-Item -Recurse -Force ".aws-sam/build"
    Write-Host "Build cache cleaned" -ForegroundColor Green
}

Write-Host ""
Write-Host "Step 2: Building SAM application..." -ForegroundColor Yellow
sam build

if ($LASTEXITCODE -ne 0) {
    Write-Host "Build failed" -ForegroundColor Red
    Set-Location ".."
    exit 1
}

Write-Host "Build successful" -ForegroundColor Green

Write-Host ""
Write-Host "Step 3: Deploying to AWS..." -ForegroundColor Yellow
sam deploy --no-confirm-changeset --force-upload

if ($LASTEXITCODE -ne 0) {
    Write-Host "Deployment failed" -ForegroundColor Red
    Set-Location ".."
    exit 1
}

Write-Host ""
Write-Host "============================================================" -ForegroundColor Green
Write-Host "Deployment Complete!" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Green

Set-Location ".."

Write-Host ""
Write-Host "Waiting 10 seconds for Lambda to update..." -ForegroundColor Yellow
Start-Sleep -Seconds 10

Write-Host ""
Write-Host "Checking processor logs..." -ForegroundColor Yellow
python check_processor_logs.py

Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "Next Steps:" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "1. Review logs to verify simplifier import works"
Write-Host "2. Test the API: python test_api.py"