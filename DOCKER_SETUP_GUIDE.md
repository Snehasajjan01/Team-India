# Docker Setup Guide for AWS SAM

## Why Docker is Needed

AWS SAM requires Docker to build Lambda functions because:
- Lambda runs on Amazon Linux 2
- Python packages often have native dependencies (C extensions)
- Building in a container ensures compatibility with the Lambda runtime
- Dependencies like Pillow, MoviePy, and pdfminer have native components

## Installing Docker on Windows

### Option 1: Docker Desktop (Easiest)

1. Download Docker Desktop from: https://www.docker.com/products/docker-desktop/
2. Run the installer
3. Restart your computer if prompted
4. Start Docker Desktop from the Start menu
5. Wait for Docker to fully start (whale icon in system tray should be steady)

### Option 2: WSL2 + Docker (Alternative)

1. Enable WSL2:
   ```powershell
   wsl --install
   ```
2. Install Docker Desktop with WSL2 backend
3. Configure Docker to use WSL2

## Verifying Docker Installation

Run these commands to verify Docker is working:

```bash
docker --version
docker ps
```

You should see the Docker version and an empty list of containers.

## After Installing Docker

Once Docker is running, you can deploy using SAM:

```bash
cd AI-for-Bharat
python copy_shared_to_processor.py
cd aws-infrastructure
sam build
sam deploy --no-confirm-changeset
```

## Alternative: Deploy Without Docker (Not Recommended)

If you cannot install Docker, you have these options:

### Option A: Use Pre-built Lambda Layers

Use public Lambda layers that include common dependencies:
- Pillow: `arn:aws:lambda:us-east-1:770693421928:layer:Klayers-p311-Pillow:1`
- Other dependencies would need separate layers

### Option B: Build on Linux/Mac

If you have access to a Linux or Mac machine:
1. Clone the repo there
2. Run `sam build` (Docker not required on Linux)
3. Copy the `.aws-sam/build` directory back to Windows
4. Run `sam deploy` on Windows

### Option C: Use AWS Cloud9

1. Create a Cloud9 environment in AWS
2. Clone your repo
3. Build and deploy from Cloud9 (Docker pre-installed)

## Current Status

Your Lambda function code has been updated, but it's missing dependencies:
- PyPDF2
- pdfminer.six
- Pillow
- MoviePy
- gTTS
- googletrans
- langdetect

Without these dependencies, the Lambda cannot process PDFs.

## Recommended Next Steps

1. Install Docker Desktop
2. Start Docker
3. Run the deployment script:
   ```bash
   cd AI-for-Bharat
   python deploy_simple.py
   ```
4. Test the API:
   ```bash
   python test_api.py
   ```
