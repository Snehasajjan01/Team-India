#!/usr/bin/env python3
"""Force update Status Lambda"""
import boto3
import zipfile
import os

print("=" * 60)
print("FORCE UPDATE STATUS LAMBDA")
print("=" * 60)

# Create zip
zip_path = "status_deployment.zip"
source_dir = "aws-infrastructure/.aws-sam/build/StatusFunction"

print("\nCreating deployment package...")
with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
    for root, dirs, files in os.walk(source_dir):
        for file in files:
            file_path = os.path.join(root, file)
            arcname = os.path.relpath(file_path, source_dir)
            zipf.write(file_path, arcname)

size_mb = os.path.getsize(zip_path) / (1024 * 1024)
print(f"✓ Package created: {size_mb:.1f} MB")

# Update Lambda
print("\nUpdating Lambda...")
lambda_client = boto3.client('lambda', region_name='us-east-1')
function_name = 'ai-bharat-status-dev-781694646599-us-east-1'

with open(zip_path, 'rb') as f:
    zip_bytes = f.read()

response = lambda_client.update_function_code(
    FunctionName=function_name,
    ZipFile=zip_bytes,
    Publish=True
)

print(f"✓ Lambda updated!")
print(f"  Version: {response['Version']}")
print(f"  Last Modified: {response['LastModified']}")

# Clean up
os.remove(zip_path)

print("\n" + "=" * 60)
print("✓ STATUS LAMBDA UPDATED!")
print("=" * 60)
print("\nTest now: python test_api.py")
print()
