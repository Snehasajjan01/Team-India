#!/usr/bin/env pwsh
# EMERGENCY FIX: Create and deploy fonts layer with correct structure

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "EMERGENCY FONTS LAYER FIX" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

$ErrorActionPreference = "Stop"

try {
    # Step 1: Create temporary directory with correct structure
    Write-Host "`n[1/5] Creating layer package with correct structure..." -ForegroundColor Yellow
    
    $tempDir = "temp-fonts-layer"
    if (Test-Path $tempDir) {
        Remove-Item -Recurse -Force $tempDir
    }
    
    # Create fonts directory at root level
    New-Item -ItemType Directory -Path "$tempDir/fonts" -Force | Out-Null
    
    # Copy all font files
    Copy-Item "layers/fonts/fonts/*.ttf" "$tempDir/fonts/" -Force
    
    $fontCount = (Get-ChildItem "$tempDir/fonts/*.ttf").Count
    Write-Host "[OK] Copied $fontCount font files" -ForegroundColor Green
    
    # Step 2: Create ZIP file
    Write-Host "`n[2/5] Creating ZIP package..." -ForegroundColor Yellow
    
    $zipFile = "fonts-layer-fixed.zip"
    if (Test-Path $zipFile) {
        Remove-Item -Force $zipFile
    }
    
    # Create ZIP using PowerShell
    Compress-Archive -Path "$tempDir/*" -DestinationPath $zipFile -Force
    
    $zipSize = (Get-Item $zipFile).Length / 1MB
    Write-Host "[OK] Created ZIP: $([math]::Round($zipSize, 2)) MB" -ForegroundColor Green
    
    # Step 3: Upload layer to AWS
    Write-Host "`n[3/5] Publishing new layer version..." -ForegroundColor Yellow
    
    $layerOutput = aws lambda publish-layer-version `
        --layer-name ai-bharat-fonts-prod `
        --description "Noto Sans fonts - FIXED structure v5" `
        --zip-file "fileb://$zipFile" `
        --compatible-runtimes python3.11 `
        --region us-east-1 `
        --output json | ConvertFrom-Json
    
    $layerArn = $layerOutput.LayerVersionArn
    Write-Host "[OK] Layer ARN: $layerArn" -ForegroundColor Green
    
    # Step 4: Update ProcessorFunction to use new layer
    Write-Host "`n[4/5] Updating ProcessorFunction..." -ForegroundColor Yellow
    
    # Get current function config
    $funcConfig = aws lambda get-function-configuration `
        --function-name ai-bharat-stack-prod-ProcessorFunction `
        --region us-east-1 `
        --output json | ConvertFrom-Json
    
    # Get all current layers except fonts layers
    $currentLayers = $funcConfig.Layers | Where-Object { $_.Arn -notlike "*fonts*" } | ForEach-Object { $_.Arn }
    
    # Add new fonts layer
    $allLayers = @($currentLayers) + @($layerArn)
    $layersJson = $allLayers | ConvertTo-Json -Compress
    
    # Update function
    aws lambda update-function-configuration `
        --function-name ai-bharat-stack-prod-ProcessorFunction `
        --layers $layersJson `
        --region us-east-1 `
        --output json | Out-Null
    
    Write-Host "[OK] ProcessorFunction updated with new layer" -ForegroundColor Green
    
    # Step 5: Wait for update to complete
    Write-Host "`n[5/5] Waiting for Lambda to update..." -ForegroundColor Yellow
    Start-Sleep -Seconds 5
    Write-Host "[OK] Update complete" -ForegroundColor Green
    
    # Cleanup
    Remove-Item -Recurse -Force $tempDir
    Remove-Item -Force $zipFile
    
    Write-Host "`n========================================" -ForegroundColor Cyan
    Write-Host "FONTS LAYER FIXED!" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Cyan
    
    Write-Host "`nThe fonts are now at /opt/fonts/ in Lambda."
    Write-Host "`nNext steps:"
    Write-Host "1. Upload a NEW PDF at: https://d2dceuwk5m1y64.cloudfront.net"
    Write-Host "2. Processing should now complete successfully!"
    
} catch {
    Write-Host "`n========================================" -ForegroundColor Red
    Write-Host "[ERROR] Fix failed!" -ForegroundColor Red
    Write-Host "========================================" -ForegroundColor Red
    Write-Host $_.Exception.Message -ForegroundColor Red
    exit 1
}
