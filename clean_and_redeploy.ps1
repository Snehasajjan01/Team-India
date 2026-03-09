Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "Cleaning Build Cache and Redeploying" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan

Set-Location aws-infrastructure

Write-Host ""
Write-Host "Cleaning build cache..." -ForegroundColor Yellow
if (Test-Path ".aws-sam/build") {
    Remove-Item -Recurse -Force ".aws-sam/build"
    Write-Host "Build cache cleaned" -ForegroundColor Green
}

Write-Host ""
Write-Host "Building SAM application..." -ForegroundColor Yellow
sam build

if ($LASTEXITCODE -ne 0) {
    Write-Host "Build failed" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "Deploying to AWS..." -ForegroundColor Yellow
sam deploy --no-confirm-changeset

if ($LASTEXITCODE -ne 0) {
    Write-Host "Deployment failed" -ForegroundColor Red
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
Write-Host "Wait 30 seconds then test with: python test_api.py" -ForegroundColor Cyan
