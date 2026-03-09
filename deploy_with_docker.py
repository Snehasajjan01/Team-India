#!/usr/bin/env python3
"""Deploy Lambda Functions with Docker"""
import subprocess
import os
import shutil
import sys

def run_command(cmd, cwd=None):
    """Run a command and return success status"""
    print(f"\nRunning: {cmd}")
    if cwd:
        print(f"In directory: {cwd}")
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            cwd=cwd,
            capture_output=True,
            text=True
        )
        print(result.stdout)
        if result.stderr:
            print(result.stderr)
        return result.returncode == 0
    except Exception as e:
        print(f"Error: {e}")
        return False

def main():
    print("=" * 60)
    print("Deploy Lambda Functions with Docker")
    print("=" * 60)
    
    # Get the script directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    aws_infra_dir = os.path.join(script_dir, "aws-infrastructure")
    
    # Step 1: Clean build cache
    print("\nStep 1: Cleaning build cache...")
    build_dir = os.path.join(aws_infra_dir, ".aws-sam")
    if os.path.exists(build_dir):
        shutil.rmtree(build_dir)
        print("Build cache cleaned")
    else:
        print("No build cache to clean")
    
    # Step 2: Copy shared modules
    print("\nStep 2: Copying shared modules to processor...")
    if not run_command("python copy_shared_to_processor.py", cwd=script_dir):
        print("Failed to copy shared modules")
        return 1
    print("Shared modules copied successfully")
    
    # Step 3: Build with Docker
    print("\nStep 3: Building SAM application with Docker...")
    print("This may take 5-10 minutes on first build...")
    if not run_command("sam build", cwd=aws_infra_dir):
        print("Build failed")
        return 1
    print("Build completed successfully")
    
    # Step 4: Deploy
    print("\nStep 4: Deploying to AWS...")
    if not run_command("sam deploy --no-confirm-changeset --no-fail-on-empty-changeset", cwd=aws_infra_dir):
        print("Deployment failed")
        return 1
    print("Deployment completed successfully")
    
    print("\n" + "=" * 60)
    print("Deployment Complete!")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Wait 10-15 seconds for Lambda to update")
    print("2. Purge the queue: python purge_queue.py")
    print("3. Test the API: python test_api.py")
    print("4. Check logs: python check_processor_logs.py")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
