#!/usr/bin/env pwsh
# EMERGENCY FIX: Attach the fonts layer to the correct function

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "ATTACHING FONTS LAYER TO FUNCTION" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

$ErrorActionPreference = "Stop"

try {
    # Step 1: Find the correct ProcessorFunction name
    Write-Host "`n[1/3] Finding ProcessorFunction..." -ForegroundColor Yellow
    
    $functions = aws lambda list-functions --region us-east-1 --output json | ConvertFrom-Json
    $processorFunc = $functions.Functions | Where-Object { $_.FunctionName -like "*processor*" -and $_.FunctionName -like "*prod*" }
    
    if (-not $processorFunc) {
        throw "ProcessorFunction not found"
    }
    
    $funcName = $processorFunc.FunctionName
    Write-Host "[OK] Found function: $funcName" -ForegroundColor Green
    
    # Step 2: Get the new fonts layer ARN
    Write-Host "`n[2/3] Getting fonts layer ARN..." -ForegroundColor Yellow
    
    $layerArn = "arn:aws:lambda:us-east-1:781694646599:layer:ai-bharat-fonts-prod:7"
    Write-Host "[OK] Layer ARN: $layerArn" -ForegroundColor Green
    
    # Step 3: Update function with new layer
    Write-Host "`n[3/3] Updating function layers..." -ForegroundColor Yellow
    
    # Get current layers (excluding old fonts layers)
    $currentLayers = $processorFunc.Layers | Where-Object { $_.Arn -notlike "*fonts*" } | ForEach-Object { $_.Arn }
    
    # Add new fonts layer
    $allLayers = @($currentLayers) + @($layerArn)
    $layersArg = ($allLayers | ForEach-Object { $_ }) -join " "
    
    # Update function
    aws lambda update-function-configuration `
        --function-name $funcName `
        --layers $allLayers `
        --region us-east-1 `
        --output json | Out-Null
    
    Write-Host "[OK] Function updated with new fonts layer" -ForegroundColor Green
    
    # Wait for update
    Write-Host "`nWaiting for Lambda to update..." -ForegroundColor Yellow
    Start-Sleep -Seconds 5
    
    Write-Host "`n========================================" -ForegroundColor Cyan
    Write-Host "FONTS LAYER ATTACHED!" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Cyan
    
    Write-Host "`nFunction: $funcName"
    Write-Host "Layer: $layerArn"
    Write-Host "`nFonts are now at /opt/fonts/ in Lambda."
    Write-Host "`nNext: Upload a PDF at https://d2dceuwk5m1y64.cloudfront.net"
    
} catch {
    Write-Host "`n========================================" -ForegroundColor Red
    Write-Host "[ERROR] Failed!" -ForegroundColor Red
    Write-Host "========================================" -ForegroundColor Red
    Write-Host $_.Exception.Message -ForegroundColor Red
    exit 1
}
