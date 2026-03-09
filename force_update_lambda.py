#!/usr/bin/env python3
"""Force update Lambda function code by creating a new deployment package"""
import boto3
import zipfile
import os
from pathlib import Path

def create_deployment_package():
    """Create a zip file with the processor code"""
    print("Creating deployment package...")
    
    zip_path = "processor_deployment.zip"
    source_dir = "aws-infrastructure/.aws-sam/build/ProcessorFunction"
    
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(source_dir):
            for file in files:
                file_path = os.path.join(root, file)
                arcname = os.path.relpath(file_path, source_dir)
                zipf.write(file_path, arcname)
                
    size_mb = os.path.getsize(zip_path) / (1024 * 1024)
    print(f"✓ Package created: {zip_path} ({size_mb:.1f} MB)")
    return zip_path

def update_lambda_function(zip_path):
    """Update Lambda function with new code"""
    print("\nUpdating Lambda function...")
    
    lambda_client = boto3.client('lambda', region_name='us-east-1')
    function_name = 'ai-bharat-processor-dev-781694646599-us-east-1'
    
    # Check package size
    size_mb = os.path.getsize(zip_path) / (1024 * 1024)
    
    if size_mb > 50:
        print(f"⚠ Package is {size_mb:.1f} MB (too large for direct upload)")
        print("Uploading to S3 first...")
        
        s3_client = boto3.client('s3', region_name='us-east-1')
        bucket = 'ai-bharat-input-dev-781694646599-us-east-1'
        key = 'lambda-deployments/processor.zip'
        
        s3_client.upload_file(zip_path, bucket, key)
        print(f"✓ Uploaded to s3://{bucket}/{key}")
        
        # Update from S3
        response = lambda_client.update_function_code(
            FunctionName=function_name,
            S3Bucket=bucket,
            S3Key=key,
            Publish=True
        )
    else:
        # Direct upload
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
    print(f"  Code Size: {response['CodeSize'] / (1024*1024):.1f} MB")
    
    # Clean up
    os.remove(zip_path)
    print(f"\n✓ Deployment package cleaned up")

def main():
    print("=" * 60)
    print("FORCE UPDATE PROCESSOR LAMBDA")
    print("=" * 60)
    print()
    
    try:
        zip_path = create_deployment_package()
        update_lambda_function(zip_path)
        
        print("\n" + "=" * 60)
        print("✓ LAMBDA FUNCTION UPDATED SUCCESSFULLY!")
        print("=" * 60)
        print("\nThe Lambda is now running the latest code.")
        print("Wait 10 seconds for the update to propagate, then test:")
        print("  python test_api.py")
        print()
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
