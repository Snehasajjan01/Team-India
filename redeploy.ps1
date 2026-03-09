Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "Redeploying AI Bharat Stack with API Gateway Fixes" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan

Set-Location aws-infrastructure

Write-Host ""
Write-Host "Building SAM application..." -ForegroundColor Yellow
sam build

if ($LASTEXITCODE -ne 0) {
    Write-Host "✗ Build failed" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "Deploying to AWS..." -ForegroundColor Yellow
sam deploy --no-confirm-changeset

if ($LASTEXITCODE -ne 0) {
    Write-Host "✗ Deployment failed" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "============================================================" -ForegroundColor Green
Write-Host "Deployment Complete!" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Green
Write-Host ""
Write-Host "Fetching API endpoints..." -ForegroundColor Yellow
Set-Location ..
python get_endpoints.py

Write-Host ""
Write-Host "Wait 30 seconds for API Gateway to stabilize, then test with:" -ForegroundColor Cyan
Write-Host "python test_api.py" -ForegroundColor White
