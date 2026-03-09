#!/usr/bin/env python3
"""Deploy the SAM-built processor with dependencies"""
import subprocess
import os
import shutil

script_dir = os.path.dirname(os.path.abspath(__file__))
build_dir = os.path.join(script_dir, "aws-infrastructure", ".aws-sam", "build", "ProcessorFunction")
zip_path = os.path.join(script_dir, "processor_full.zip")

if not os.path.exists(build_dir):
    print("ERROR: Build directory not found. Run SAM build first.")
    exit(1)

print(f"Creating ZIP from: {build_dir}")
shutil.make_archive(zip_path.replace('.zip', ''), 'zip', build_dir)

print("Updating Lambda...")
result = subprocess.run(
    ['aws', 'lambda', 'update-function-code', 
     '--function-name', 'ai-bharat-processor-dev-781694646599-us-east-1',
     '--zip-file', f'fileb://{zip_path}'],
    capture_output=True,
    text=True
)

if result.returncode == 0:
    print("✓ Lambda updated with full dependencies!")
    print("Wait 15 seconds then test.")
    os.remove(zip_path)
else:
    print(f"✗ Failed: {result.stderr}")
