Push-Location aws-infrastructure
Remove-Item -Recurse -Force .aws-sam/build -ErrorAction SilentlyContinue
sam build
sam deploy --no-confirm-changeset --force-upload
Pop-Location
Write-Host "Waiting 10 seconds..." -ForegroundColor Yellow
Start-Sleep -Seconds 10
python check_processor_logs.py
