Write-Host "Deploying without Lambda Layer..." -ForegroundColor Cyan
Push-Location aws-infrastructure
Remove-Item -Recurse -Force .aws-sam/build -ErrorAction SilentlyContinue
sam build
sam deploy --no-confirm-changeset
Pop-Location
Write-Host "Waiting 15 seconds..." -ForegroundColor Yellow
Start-Sleep -Seconds 15
python check_processor_logs.py
