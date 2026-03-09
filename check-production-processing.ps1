#!/usr/bin/env pwsh
# Check the most recent processor logs to verify fonts are working

Write-Host "Checking production processor logs..." -ForegroundColor Cyan
Write-Host ""

# Get the most recent logs from processor
aws logs tail /aws/lambda/ai-bharat-processor-prod-781694646599-us-east-1 --since 30m --format short

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "Log check complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
