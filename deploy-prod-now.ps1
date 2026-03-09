# Quick Production Deployment Script

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "AI Bharat - Production Deployment" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$ErrorActionPreference = "Stop"

try {

    # Step 1: Verify prerequisites
    Write-Host "[1/4] Verifying prerequisites..." -ForegroundColor Yellow
    
    # Check SAM CLI
    try {
        $samVersion = sam --version 2>&1
        Write-Host "  [OK] SAM CLI: $samVersion" -ForegroundColor Green
    }
    catch {
        Write-Host "  [ERROR] SAM CLI not found" -ForegroundColor Red
        Write-Host "  Install from: https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/install-sam-cli.html" -ForegroundColor Yellow
        exit 1
    }

    # Check AWS credentials
    try {
        $identity = aws sts get-caller-identity 2>&1 | ConvertFrom-Json
        Write-Host "  [OK] AWS Account: $($identity.Account)" -ForegroundColor Green
        Write-Host "  [OK] User/Role: $($identity.Arn.Split('/')[-1])" -ForegroundColor Green
    }
    catch {
        Write-Host "  [ERROR] AWS credentials not configured" -ForegroundColor Red
        Write-Host "  Run: aws configure" -ForegroundColor Yellow
        exit 1
    }

    Write-Host ""

    # Step 2: Confirmation
    Write-Host "[2/4] Deployment Confirmation" -ForegroundColor Yellow
    Write-Host "  Stack: ai-bharat-stack-prod" -ForegroundColor White
    Write-Host "  Region: us-east-1" -ForegroundColor White
    Write-Host "  Account: $($identity.Account)" -ForegroundColor White
    Write-Host ""

    $confirm = Read-Host "Deploy to production? (yes/no)"

    if ($confirm -ne "yes") {
        Write-Host "Deployment cancelled." -ForegroundColor Yellow
        exit 0
    }

    Write-Host ""

    # Step 3: Build and Deploy
    Write-Host "[3/4] Building and deploying..." -ForegroundColor Yellow

    Push-Location "aws-infrastructure"

    Write-Host "  Building application..." -ForegroundColor Gray
    sam build

    if ($LASTEXITCODE -ne 0) {
        throw "Build failed"
    }

    Write-Host "  Deploying to production..." -ForegroundColor Gray
    sam deploy --config-env prod --resolve-s3

    if ($LASTEXITCODE -ne 0) {
        throw "Deployment failed"
    }

    Pop-Location

    Write-Host "  [OK] Deployment complete!" -ForegroundColor Green
    Write-Host ""

    # Step 4: Retrieve outputs
    Write-Host "[4/4] Retrieving endpoints..." -ForegroundColor Yellow

    $apiQuery = "Stacks[0].Outputs[?OutputKey=='ApiEndpoint'].OutputValue"
    $frontendQuery = "Stacks[0].Outputs[?OutputKey=='FrontendUrl'].OutputValue"

    $apiEndpoint = aws cloudformation describe-stacks `
        --stack-name ai-bharat-stack-prod `
        --query $apiQuery `
        --output text `
        --region us-east-1

    $frontendUrl = aws cloudformation describe-stacks `
        --stack-name ai-bharat-stack-prod `
        --query $frontendQuery `
        --output text `
        --region us-east-1

    Write-Host ""
    Write-Host "========================================" -ForegroundColor Green
    Write-Host "Deployment Successful!" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Green
    Write-Host ""

    Write-Host "API Endpoint:" -ForegroundColor Cyan
    Write-Host "  $apiEndpoint" -ForegroundColor White
    Write-Host ""

    Write-Host "Frontend URL:" -ForegroundColor Cyan
    Write-Host "  $frontendUrl" -ForegroundColor White
    Write-Host ""

    # Save endpoints
    @{
        apiEndpoint = $apiEndpoint
        frontendUrl = $frontendUrl
        deployedAt = (Get-Date).ToString("yyyy-MM-dd HH:mm:ss")
    } | ConvertTo-Json | Out-File "production-endpoints.json"

    Write-Host "[OK] Endpoints saved to production-endpoints.json" -ForegroundColor Green
    Write-Host ""

}
catch {

    Write-Host ""
    Write-Host "========================================" -ForegroundColor Red
    Write-Host "Deployment Failed!" -ForegroundColor Red
    Write-Host "========================================" -ForegroundColor Red
    Write-Host "Error: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host ""

    exit 1
}