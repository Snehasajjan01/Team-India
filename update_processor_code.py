#!/usr/bin/env python3
"""Update Processor Lambda code without SAM build"""
import subprocess
import os
import shutil
import zipfile
import sys

def create_deployment_package():
    """Create a ZIP file with all processor code"""
    print("\nCreating deployment package...")
    
    # Create temp directory
    temp_dir = "temp_lambda_package"
    if os.path.exists(temp_dir):
        shutil.rmtree(temp_dir)
    os.makedirs(temp_dir)
    
    # Copy all processor files
    processor_dir = "lambda/processor"
    for file in os.listdir(processor_dir):
        if file.endswith('.py'):
            src = os.path.join(processor_dir, file)
            dst = os.path.join(temp_dir, file)
            shutil.copy2(src, dst)
            print(f"  Copied: {file}")
    
    # Create ZIP file
    zip_path = "processor_lambda.zip"
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(temp_dir):
            for file in files:
                file_path = os.path.join(root, file)
                arcname = os.path.relpath(file_path, temp_dir)
                zipf.write(file_path, arcname)
                print(f"  Added to ZIP: {arcname}")
    
    # Cleanup
    shutil.rmtree(temp_dir)
    
    print(f"\n✓ Created deployment package: {zip_path}")
    return zip_path

def update_lambda_function(zip_path):
    """Update Lambda function code using AWS CLI"""
    print("\nUpdating Lambda function...")
    
    function_name = "ai-bharat-processor-dev-781694646599-us-east-1"
    
    cmd = f'aws lambda update-function-code --function-name {function_name} --zip-file fileb://{zip_path}'
    
    print(f"Running: {cmd}")
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    
    if result.returncode == 0:
        print("\n✓ Lambda function updated successfully!")
        print(result.stdout)
        return True
    else:
        print("\n✗ Failed to update Lambda function")
        print(result.stderr)
        return False

def main():
    print("=" * 60)
    print("Update Processor Lambda Code")
    print("=" * 60)
    
    # Change to script directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    
    # Step 1: Copy shared modules
    print("\nStep 1: Copying shared modules to processor...")
    result = subprocess.run("python copy_shared_to_processor.py", shell=True, capture_output=True, text=True)
    if result.returncode != 0:
        print("Failed to copy shared modules")
        print(result.stderr)
        return 1
    print(result.stdout)
    
    # Step 2: Create deployment package
    print("\nStep 2: Creating deployment package...")
    zip_path = create_deployment_package()
    
    # Step 3: Update Lambda function
    print("\nStep 3: Updating Lambda function...")
    if not update_lambda_function(zip_path):
        return 1
    
    # Cleanup
    if os.path.exists(zip_path):
        os.remove(zip_path)
        print(f"\nCleaned up: {zip_path}")
    
    print("\n" + "=" * 60)
    print("Update Complete!")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Wait 10-15 seconds for Lambda to update")
    print("2. Run: python check_processor_logs.py")
    print("3. Test the API with: python test_api.py")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
