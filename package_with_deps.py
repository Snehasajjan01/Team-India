#!/usr/bin/env python3
"""Package Lambda with dependencies without Docker"""
import subprocess
import os
import shutil
import zipfile
import sys

def install_dependencies():
    """Install dependencies to a local directory"""
    print("\nInstalling dependencies...")
    
    # Create package directory
    package_dir = "lambda_package"
    if os.path.exists(package_dir):
        shutil.rmtree(package_dir)
    os.makedirs(package_dir)
    
    # Install dependencies
    requirements = [
        "PyPDF2==3.0.1",
        "pdfminer.six==20221105",
        "Pillow==10.0.0",
        "moviepy==1.0.3",
        "gTTS==2.3.2",
        "googletrans==4.0.0rc1",
        "langdetect==1.0.9",
        "boto3",
        "requests"
    ]
    
    for req in requirements:
        print(f"  Installing {req}...")
        cmd = f'pip install {req} --target {package_dir} --upgrade'
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"    Warning: {result.stderr}")
    
    print("✓ Dependencies installed")
    return package_dir

def create_deployment_package(package_dir):
    """Create ZIP file with code and dependencies"""
    print("\nCreating deployment package...")
    
    # Copy processor files to package directory
    processor_dir = "lambda/processor"
    for file in os.listdir(processor_dir):
        if file.endswith('.py'):
            src = os.path.join(processor_dir, file)
            dst = os.path.join(package_dir, file)
            shutil.copy2(src, dst)
            print(f"  Copied: {file}")
    
    # Create ZIP file
    zip_path = "processor_with_deps.zip"
    print(f"\nCreating ZIP: {zip_path}")
    
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(package_dir):
            # Skip __pycache__ and .dist-info directories
            dirs[:] = [d for d in dirs if not d.endswith(('.dist-info', '__pycache__', '.egg-info'))]
            
            for file in files:
                if file.endswith('.pyc'):
                    continue
                    
                file_path = os.path.join(root, file)
                arcname = os.path.relpath(file_path, package_dir)
                zipf.write(file_path, arcname)
    
    # Get ZIP size
    zip_size_mb = os.path.getsize(zip_path) / (1024 * 1024)
    print(f"✓ Created deployment package: {zip_path} ({zip_size_mb:.2f} MB)")
    
    if zip_size_mb > 50:
        print("\n⚠ Warning: Package is larger than 50MB!")
        print("You may need to use Lambda Layers for dependencies.")
        return None
    
    return zip_path

def update_lambda(zip_path):
    """Update Lambda function code"""
    print("\nUpdating Lambda function...")
    
    function_name = "ai-bharat-processor-dev-781694646599-us-east-1"
    
    cmd = f'aws lambda update-function-code --function-name {function_name} --zip-file fileb://{zip_path}'
    
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    
    if result.returncode == 0:
        print("✓ Lambda function updated successfully!")
        return True
    else:
        print(f"✗ Failed to update Lambda function")
        print(result.stderr)
        return False

def main():
    print("=" * 60)
    print("Package Lambda with Dependencies (No Docker)")
    print("=" * 60)
    print("\n⚠ Warning: This installs dependencies for your local OS")
    print("They may not be compatible with Lambda's Amazon Linux 2")
    print("For production, use Docker with SAM build")
    print("\nPress Ctrl+C to cancel, or wait 5 seconds to continue...")
    
    try:
        import time
        time.sleep(5)
    except KeyboardInterrupt:
        print("\nCancelled")
        return 1
    
    # Change to script directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    
    # Step 1: Copy shared modules
    print("\nStep 1: Copying shared modules...")
    result = subprocess.run("python copy_shared_to_processor.py", shell=True, capture_output=True, text=True)
    if result.returncode != 0:
        print("Failed to copy shared modules")
        return 1
    print(result.stdout)
    
    # Step 2: Install dependencies
    print("\nStep 2: Installing dependencies...")
    package_dir = install_dependencies()
    
    # Step 3: Create deployment package
    print("\nStep 3: Creating deployment package...")
    zip_path = create_deployment_package(package_dir)
    
    if not zip_path:
        print("\nPackage too large. Please use Docker with SAM.")
        return 1
    
    # Step 4: Update Lambda
    print("\nStep 4: Updating Lambda function...")
    if not update_lambda(zip_path):
        return 1
    
    # Cleanup
    if os.path.exists(package_dir):
        shutil.rmtree(package_dir)
    if os.path.exists(zip_path):
        os.remove(zip_path)
    
    print("\n" + "=" * 60)
    print("Update Complete!")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Wait 10-15 seconds for Lambda to update")
    print("2. Run: python test_processor_directly.py")
    print("3. If it works, test the full API: python test_api.py")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
