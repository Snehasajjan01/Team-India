Write-Host "Deploying with inline simplify_text..." -ForegroundColor Cyan
Push-Location aws-infrastructure
Remove-Item -Recurse -Force .aws-sam/build -ErrorAction SilentlyContinue
sam build
sam deploy --no-confirm-changeset
Pop-Location
Start-Sleep -Seconds 15
python check_processor_logs.py
Write-Host ""
Write-Host "Test with: python test_api.py" -ForegroundColor Green
