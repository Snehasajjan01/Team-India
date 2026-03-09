#!/usr/bin/env python3
"""Deploy large Lambda via S3"""
import subprocess
import os

script_dir = os.path.dirname(os.path.abspath(__file__))
zip_path = os.path.join(script_dir, "processor_full.zip")
bucket = "ai-bharat-input-dev-781694646599-us-east-1"
s3_key = "lambda-code/processor.zip"

print("Uploading to S3...")
result = subprocess.run(
    ['aws', 's3', 'cp', zip_path, f's3://{bucket}/{s3_key}'],
    capture_output=True,
    text=True
)

if result.returncode != 0:
    print(f"✗ S3 upload failed: {result.stderr}")
    exit(1)

print("✓ Uploaded to S3")
print("Updating Lambda from S3...")

result = subprocess.run(
    ['aws', 'lambda', 'update-function-code',
     '--function-name', 'ai-bharat-processor-dev-781694646599-us-east-1',
     '--s3-bucket', bucket,
     '--s3-key', s3_key],
    capture_output=True,
    text=True
)

if result.returncode == 0:
    print("✓ Lambda updated!")
    print("Wait 15 seconds then test with: python test_api.py")
else:
    print(f"✗ Failed: {result.stderr}")
