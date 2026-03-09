# PowerShell script to download Noto Sans fonts for multilingual support
# Downloads fonts from GitHub notofonts repositories

$fontsDir = "layers/fonts"

# Create fonts directory if it doesn't exist
if (-not (Test-Path $fontsDir)) {
    New-Item -ItemType Directory -Path $fontsDir -Force
    Write-Host "Created directory: $fontsDir"
}

# Define font download URLs from GitHub raw content
# Using the notofonts GitHub organization repositories
$fonts = @{
    "NotoSans-Regular.ttf" = "https://github.com/notofonts/latin-greek-cyrillic/raw/main/fonts/NotoSans/hinted/ttf/NotoSans-Regular.ttf"
    "NotoSansDevanagari-Regular.ttf" = "https://github.com/notofonts/devanagari/raw/main/fonts/NotoSansDevanagari/hinted/ttf/NotoSansDevanagari-Regular.ttf"
    "NotoSansTamil-Regular.ttf" = "https://github.com/notofonts/tamil/raw/main/fonts/NotoSansTamil/hinted/ttf/NotoSansTamil-Regular.ttf"
    "NotoSansTelugu-Regular.ttf" = "https://github.com/notofonts/telugu/raw/main/fonts/NotoSansTelugu/hinted/ttf/NotoSansTelugu-Regular.ttf"
    "NotoSansKannada-Regular.ttf" = "https://github.com/notofonts/kannada/raw/main/fonts/NotoSansKannada/hinted/ttf/NotoSansKannada-Regular.ttf"
    "NotoSansMalayalam-Regular.ttf" = "https://github.com/notofonts/malayalam/raw/main/fonts/NotoSansMalayalam/hinted/ttf/NotoSansMalayalam-Regular.ttf"
    "NotoSansBengali-Regular.ttf" = "https://github.com/notofonts/bengali/raw/main/fonts/NotoSansBengali/hinted/ttf/NotoSansBengali-Regular.ttf"
    "NotoSansGujarati-Regular.ttf" = "https://github.com/notofonts/gujarati/raw/main/fonts/NotoSansGujarati/hinted/ttf/NotoSansGujarati-Regular.ttf"
    "NotoSansGurmukhi-Regular.ttf" = "https://github.com/notofonts/gurmukhi/raw/main/fonts/NotoSansGurmukhi/hinted/ttf/NotoSansGurmukhi-Regular.ttf"
    "NotoSansArabic-Regular.ttf" = "https://github.com/notofonts/arabic/raw/main/fonts/NotoSansArabic/hinted/ttf/NotoSansArabic-Regular.ttf"
    "NotoSansOriya-Regular.ttf" = "https://github.com/notofonts/oriya/raw/main/fonts/NotoSansOriya/hinted/ttf/NotoSansOriya-Regular.ttf"
}

Write-Host "Starting font downloads..."
Write-Host ""

$successCount = 0
$failCount = 0

foreach ($font in $fonts.GetEnumerator()) {
    $fileName = $font.Key
    $url = $font.Value
    $outputPath = Join-Path $fontsDir $fileName
    
    Write-Host "Downloading $fileName..."
    
    try {
        Invoke-WebRequest -Uri $url -OutFile $outputPath -ErrorAction Stop
        
        # Verify file was downloaded and has content
        if ((Test-Path $outputPath) -and ((Get-Item $outputPath).Length -gt 0)) {
            $fileSize = (Get-Item $outputPath).Length
            Write-Host "  ✓ Success - Downloaded $fileName ($([math]::Round($fileSize/1KB, 2)) KB)" -ForegroundColor Green
            $successCount++
        } else {
            Write-Host "  ✗ Failed - File is empty or not created" -ForegroundColor Red
            $failCount++
        }
    }
    catch {
        Write-Host "  ✗ Failed - $($_.Exception.Message)" -ForegroundColor Red
        $failCount++
    }
    
    Write-Host ""
}

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Download Summary:" -ForegroundColor Cyan
Write-Host "  Successful: $successCount" -ForegroundColor Green
Write-Host "  Failed: $failCount" -ForegroundColor Red
Write-Host "========================================" -ForegroundColor Cyan

if ($failCount -gt 0) {
    Write-Host ""
    Write-Host "Some fonts failed to download. Please check the URLs or try downloading manually." -ForegroundColor Yellow
    exit 1
} else {
    Write-Host ""
    Write-Host "All fonts downloaded successfully!" -ForegroundColor Green
    exit 0
}
