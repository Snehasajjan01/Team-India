# AI Bharat Backend Production Deployment Script
# This script deploys the backend to production environment

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "AI Bharat Backend Production Deployment" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if SAM CLI is installed
Write-Host "Checking AWS SAM CLI installation..." -ForegroundColor Yellow
try {
    $samVersion = sam --version
    Write-Host "[OK] SAM CLI is installed: $samVersion" -ForegroundColor Green
} catch {
    Write-Host "[ERROR] SAM CLI is not installed or not in PATH" -ForegroundColor Red
    Write-Host "Install SAM CLI: https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/install-sam-cli.html" -ForegroundColor Red
    exit 1
}

# Check AWS credentials
Write-Host "Checking AWS credentials..." -ForegroundColor Yellow
try {
    $awsIdentity = aws sts get-caller-identity 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "[OK] AWS credentials are configured" -ForegroundColor Green
        $identity = $awsIdentity | ConvertFrom-Json
        Write-Host "Account: $($identity.Account)" -ForegroundColor Gray
        Write-Host "User/Role: $($identity.Arn)" -ForegroundColor Gray
    } else {
        Write-Host "[ERROR] AWS credentials are not configured" -ForegroundColor Red
        Write-Host "Run: aws configure" -ForegroundColor Red
        exit 1
    }
} catch {
    Write-Host "[ERROR] AWS CLI is not installed or credentials are not configured" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Production Deployment Confirmation" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "You are about to deploy to PRODUCTION environment:" -ForegroundColor Yellow
Write-Host "Stack Name: ai-bharat-stack-prod"
Write-Host "Region: us-east-1"
Write-Host "Environment: prod"
Write-Host ""

$confirmation = Read-Host "Do you want to proceed? (yes/no)"

if ($confirmation -ne "yes") {
    Write-Host "Deployment cancelled." -ForegroundColor Yellow
    exit 0
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Step 1: Building Application" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Navigate to aws-infrastructure
Set-Location "aws-infrastructure"

Write-Host "Building SAM application..." -ForegroundColor Yellow
sam build

if ($LASTEXITCODE -ne 0) {
    Write-Host "[ERROR] Build failed" -ForegroundColor Red
    Set-Location ".."
    exit 1
}

Write-Host "[OK] Build completed successfully" -ForegroundColor Green
Write-Host ""

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Step 2: Deploying to Production" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Deploying to production environment..."
Write-Host "This may take 5-10 minutes..." -ForegroundColor Gray
Write-Host ""

sam deploy --config-env prod

if ($LASTEXITCODE -ne 0) {
    Write-Host "[ERROR] Deployment failed" -ForegroundColor Red
    Set-Location ".."
    exit 1
}

Write-Host ""
Write-Host "[OK] Deployment completed successfully" -ForegroundColor Green
Write-Host ""

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Step 3: Retrieving Stack Outputs" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Retrieving production endpoints..." -ForegroundColor Yellow

$stackOutputs = aws cloudformation describe-stacks `
    --stack-name ai-bharat-stack-prod `
    --query "Stacks[0].Outputs" `
    --output json | ConvertFrom-Json

Write-Host ""
Write-Host "========================================"
Write-Host "Production Deployment Complete!"
Write-Host "========================================"
Write-Host ""

foreach ($output in $stackOutputs) {
    Write-Host "$($output.OutputKey):" -ForegroundColor Cyan
    Write-Host "$($output.OutputValue)"
    Write-Host ""
}

# Save outputs
$outputFile = "production-endpoints.json"
$stackOutputs | ConvertTo-Json -Depth 10 | Out-File $outputFile

Write-Host "[OK] Endpoints saved to: $outputFile" -ForegroundColor Green

Set-Location ".."

Write-Host ""
Write-Host "Deployment script completed successfully!" -ForegroundColor Green