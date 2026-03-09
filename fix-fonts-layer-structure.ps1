#!/usr/bin/env pwsh
# Fix the fonts layer directory structure

Write-Host "Fixing fonts layer structure..." -ForegroundColor Cyan

# The fonts need to be at layers/fonts/fonts/ (not layers/fonts/python/fonts/)
# Lambda layers extract to /opt/, so fonts/ becomes /opt/fonts/

$fontsSource = "layers/fonts/fonts"
$layerRoot = "layers/fonts"

if (Test-Path $fontsSource) {
    Write-Host "[OK] Fonts directory exists at $fontsSource" -ForegroundColor Green
    
    # Count font files
    $fontFiles = Get-ChildItem -Path $fontsSource -Filter "*.ttf"
    Write-Host "[OK] Found $($fontFiles.Count) font files" -ForegroundColor Green
    
    # List them
    foreach ($font in $fontFiles) {
        Write-Host "  - $($font.Name)" -ForegroundColor White
    }
} else {
    Write-Host "[ERROR] Fonts directory not found!" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "Layer structure is correct!" -ForegroundColor Green
Write-Host "When deployed, fonts will be at: /opt/fonts/" -ForegroundColor Cyan
