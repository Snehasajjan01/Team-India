#!/usr/bin/env python3
"""Direct fix - update only processor Lambda code"""
import subprocess
import os
import shutil
import zipfile

# Copy shared modules
print("Copying shared modules...")
subprocess.run("python copy_shared_to_processor.py", shell=True, cwd=os.path.dirname(__file__))

# Create ZIP
print("Creating ZIP...")
os.chdir(os.path.join(os.path.dirname(__file__), "lambda", "processor"))

with zipfile.ZipFile("../../processor.zip", 'w', zipfile.ZIP_DEFLATED) as zipf:
    for root, dirs, files in os.walk("."):
        for file in files:
            if file.endswith('.py'):
                zipf.write(os.path.join(root, file), file)

os.chdir("../..")

# Update Lambda
print("Updating Lambda...")
result = subprocess.run(
    "aws lambda update-function-code --function-name ai-bharat-processor-dev-781694646599-us-east-1 --zip-file fileb://processor.zip",
    shell=True,
    capture_output=True,
    text=True
)

print(result.stdout)
if result.returncode == 0:
    print("\n✓ Updated! Wait 10 seconds then test.")
    os.remove("processor.zip")
else:
    print(f"\n✗ Failed: {result.stderr}")
