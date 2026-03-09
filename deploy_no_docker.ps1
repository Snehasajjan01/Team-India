# Deploy without Docker by using --use-container false
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "Deploy Lambda Functions Without Docker" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan

# Step 1: Clean build cache
Write-Host "`nStep 1: Cleaning build cache..." -ForegroundColor Yellow
if (Test-Path "aws-infrastructure/.aws-sam") {
    Remove-Item -Recurse -Force "aws-infrastructure/.aws-sam"
    Write-Host "Build cache cleaned" -ForegroundColor Green
} else {
    Write-Host "No build cache to clean" -ForegroundColor Green
}

# Step 2: Copy fixed shared modules to processor
Write-Host "`nStep 2: Copying shared modules to processor..." -ForegroundColor Yellow
python copy_shared_to_processor.py
if ($LASTEXITCODE -eq 0) {
    Write-Host "Shared modules copied successfully" -ForegroundColor Green
} else {
    Write-Host "Failed to copy shared modules" -ForegroundColor Red
    exit 1
}

# Step 3: Build without Docker
Write-Host "`nStep 3: Building SAM application (without Docker)..." -ForegroundColor Yellow
Set-Location aws-infrastructure
sam build --use-container false
if ($LASTEXITCODE -ne 0) {
    Write-Host "Build failed" -ForegroundColor Red
    Set-Location ..
    exit 1
}
Write-Host "Build completed successfully" -ForegroundColor Green

# Step 4: Deploy
Write-Host "`nStep 4: Deploying to AWS..." -ForegroundColor Yellow
sam deploy --no-confirm-changeset --no-fail-on-empty-changeset
if ($LASTEXITCODE -ne 0) {
    Write-Host "Deployment failed" -ForegroundColor Red
    Set-Location ..
    exit 1
}
Write-Host "Deployment completed successfully" -ForegroundColor Green

Set-Location ..

Write-Host "`n============================================================" -ForegroundColor Cyan
Write-Host "Deployment Complete!" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "`nNext steps:" -ForegroundColor Yellow
Write-Host "1. Run: python get_endpoints.py" -ForegroundColor White
Write-Host "2. Run: python check_processor_logs.py" -ForegroundColor White
Write-Host "3. Test the API with: python test_api.py" -ForegroundColor White
