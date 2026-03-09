#!/usr/bin/env pwsh
# Force complete redeployment with Lambda cold start

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "FORCE COMPLETE REDEPLOYMENT" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

$ErrorActionPreference = "Stop"

try {
    # Step 1: Update layer version marker
    Write-Host "`n[1/5] Updating layer version marker..." -ForegroundColor Yellow
    $timestamp = Get-Date -Format "yyyyMMddHHmmss"
    Set-Content -Path "layers/fonts/.layer-version" -Value "v4-$timestamp"
    Write-Host "[OK] Layer version: v4-$timestamp" -ForegroundColor Green
    
    # Step 2: Clean build cache
    Write-Host "`n[2/5] Cleaning SAM build cache..." -ForegroundColor Yellow
    if (Test-Path ".aws-sam") {
        Remove-Item -Recurse -Force ".aws-sam"
        Write-Host "[OK] Build cache cleared" -ForegroundColor Green
    } else {
        Write-Host "[OK] No cache to clear" -ForegroundColor Green
    }
    
    # Step 3: Build with SAM
    Write-Host "`n[3/5] Building with SAM..." -ForegroundColor Yellow
    Push-Location aws-infrastructure
    sam build
    if ($LASTEXITCODE -ne 0) {
        throw "SAM build failed"
    }
    Write-Host "[OK] Build successful" -ForegroundColor Green
    
    # Step 4: Deploy to production
    Write-Host "`n[4/5] Deploying to production..." -ForegroundColor Yellow
    sam deploy `
        --stack-name ai-bharat-stack-prod `
        --parameter-overrides Environment=prod `
        --capabilities CAPABILITY_IAM `
        --region us-east-1 `
        --no-confirm-changeset `
        --no-fail-on-empty-changeset `
        --resolve-s3
    
    if ($LASTEXITCODE -ne 0) {
        throw "SAM deploy failed"
    }
    Write-Host "[OK] Deployment successful" -ForegroundColor Green
    Pop-Location
    
    # Step 5: Force Lambda cold start by updating environment variable
    Write-Host "`n[5/5] Forcing Lambda cold start..." -ForegroundColor Yellow
    $envVars = aws lambda get-function-configuration `
        --function-name ai-bharat-stack-prod-ProcessorFunction `
        --region us-east-1 `
        --query 'Environment.Variables' `
        --output json | ConvertFrom-Json
    
    # Add a timestamp to force update
    $envVars | Add-Member -NotePropertyName "LAYER_VERSION" -NotePropertyValue "v4-$timestamp" -Force
    
    $envVarsJson = $envVars | ConvertTo-Json -Compress
    
    aws lambda update-function-configuration `
        --function-name ai-bharat-stack-prod-ProcessorFunction `
        --environment "Variables=$envVarsJson" `
        --region us-east-1 | Out-Null
    
    Write-Host "[OK] Lambda configuration updated - cold start will occur on next invocation" -ForegroundColor Green
    
    Write-Host "`n========================================" -ForegroundColor Cyan
    Write-Host "DEPLOYMENT COMPLETE!" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Cyan
    
    Write-Host "`nNext steps:" -ForegroundColor Yellow
    Write-Host "1. Upload a NEW PDF at: https://d2dceuwk5m1y64.cloudfront.net"
    Write-Host "2. Wait 30 seconds for processing"
    Write-Host "3. Check logs: python check_processor_logs_now.py"
    Write-Host "`nThe Lambda will do a cold start and load the new fonts layer."
    
} catch {
    Write-Host "`n========================================" -ForegroundColor Red
    Write-Host "[ERROR] Deployment failed!" -ForegroundColor Red
    Write-Host "========================================" -ForegroundColor Red
    Write-Host $_.Exception.Message -ForegroundColor Red
    exit 1
}
