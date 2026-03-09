#!/usr/bin/env pwsh
# Verify what's actually in the Lambda's /opt/fonts directory

Write-Host "Checking Lambda configuration..." -ForegroundColor Cyan
Write-Host ""

# Get Lambda function configuration
Write-Host "Lambda layers attached to ProcessorFunction:" -ForegroundColor Yellow
aws lambda get-function-configuration --function-name ai-bharat-processor-prod-781694646599-us-east-1 --query 'Layers[*].[Arn, CodeSize]' --output table

Write-Host ""
Write-Host "Checking if fonts layer exists in the account:" -ForegroundColor Yellow
aws lambda list-layers --query 'Layers[?contains(LayerName, `Font`)]' --output table

Write-Host ""
Write-Host "Getting latest version of fonts layer:" -ForegroundColor Yellow
aws lambda list-layer-versions --layer-name ai-bharat-stack-prod-FontsLayer --max-items 5 --query 'LayerVersions[*].[Version, Description, CreatedDate]' --output table
