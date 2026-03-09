#!/usr/bin/env pwsh
# Deploy final fixes for video and audio

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "DEPLOYING FINAL FIXES" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

$ErrorActionPreference = "Stop"

try {
    Write-Host "`n[1/3] Building with SAM..." -ForegroundColor Yellow
    Push-Location aws-infrastructure
    sam build
    if ($LASTEXITCODE -ne 0) {
        throw "SAM build failed"
    }
    Write-Host "[OK] Build successful" -ForegroundColor Green
    
    Write-Host "`n[2/3] Deploying to production..." -ForegroundColor Yellow
    sam deploy `
        --stack-name ai-bharat-stack-prod `
        --parameter-overrides Environment=prod `
        --capabilities CAPABILITY_IAM `
        --region us-east-1 `
        --no-confirm-changeset `
        --resolve-s3
    
    if ($LASTEXITCODE -ne 0) {
        throw "SAM deploy failed"
    }
    Write-Host "[OK] Deployment successful" -ForegroundColor Green
    Pop-Location
    
    Write-Host "`n[3/3] Waiting for Lambda to update..." -ForegroundColor Yellow
    Start-Sleep -Seconds 5
    Write-Host "[OK] Update complete" -ForegroundColor Green
    
    Write-Host "`n========================================" -ForegroundColor Cyan
    Write-Host "DEPLOYMENT COMPLETE!" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Cyan
    
    Write-Host "`nFixes applied:"
    Write-Host "1. Video generator now uses /tmp for temp files"
    Write-Host "2. All Polly voices now use correct engine (neural)"
    Write-Host "`nTest at: https://d2dceuwk5m1y64.cloudfront.net"
    
} catch {
    Write-Host "`n========================================" -ForegroundColor Red
    Write-Host "[ERROR] Deployment failed!" -ForegroundColor Red
    Write-Host "========================================" -ForegroundColor Red
    Write-Host $_.Exception.Message -ForegroundColor Red
    exit 1
}
