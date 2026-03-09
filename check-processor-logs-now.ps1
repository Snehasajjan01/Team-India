# Check Processor Lambda Logs
Write-Host "Fetching Processor Lambda logs..." -ForegroundColor Cyan

$lambdaName = "/aws/lambda/ai-bharat-stack-prod-ProcessorFunction"
$since = "1h"   # last 1 hour
$outputFile = "processor-logs.json"

try {
    # Tail logs and save to file
    aws logs tail $lambdaName --since $since --format json | Tee-Object -FilePath $outputFile
    Write-Host "✓ Logs fetched successfully!" -ForegroundColor Green
    Write-Host "Saved to: $outputFile" -ForegroundColor Yellow
}
catch {
    Write-Host "✗ Failed to fetch logs" -ForegroundColor Red
    Write-Host ("Error: " + $_.ToString()) -ForegroundColor Red
}