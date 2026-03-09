Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "Deploying with Workaround (Bypass Lambda Layer)" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan

Write-Host ""
Write-Host "Step 1: Copying shared modules to processor..." -ForegroundColor Yellow
python copy_shared_to_processor.py

Write-Host ""
Write-Host "Step 2: Building SAM application..." -ForegroundColor Yellow
Push-Location aws-infrastructure
Remove-Item -Recurse -Force .aws-sam/build -ErrorAction SilentlyContinue
sam build

if ($LASTEXITCODE -ne 0) {
    Write-Host "Build failed" -ForegroundColor Red
    Pop-Location
    exit 1
}

Write-Host ""
Write-Host "Step 3: Deploying to AWS..." -ForegroundColor Yellow
sam deploy --no-confirm-changeset

if ($LASTEXITCODE -ne 0) {
    Write-Host "Deployment failed" -ForegroundColor Red
    Pop-Location
    exit 1
}

Pop-Location

Write-Host ""
Write-Host "============================================================" -ForegroundColor Green
Write-Host "Deployment Complete!" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Green

Write-Host ""
Write-Host "Waiting 10 seconds for Lambda to update..." -ForegroundColor Yellow
Start-Sleep -Seconds 10

Write-Host ""
Write-Host "Checking processor logs..." -ForegroundColor Yellow
python check_processor_logs.py

Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "Next: Test with python test_api.py" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
