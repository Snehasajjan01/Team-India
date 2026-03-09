#!/usr/bin/env python3
"""
Quick script to check if a job completed successfully
"""
import boto3
import sys

if len(sys.argv) < 2:
    print("Usage: python check-job-status.py <job_id>")
    sys.exit(1)

job_id = sys.argv[1]
s3 = boto3.client('s3')
bucket = 'ai-bharat-output-prod-781694646599-us-east-1'

print(f"Checking job {job_id}...")
print(f"Bucket: {bucket}")
print()

# List all files for this job
try:
    response = s3.list_objects_v2(
        Bucket=bucket,
        Prefix=f'{job_id}/'
    )
    
    if 'Contents' not in response:
        print(f"❌ No files found for job {job_id}")
        sys.exit(1)
    
    files = [obj['Key'] for obj in response['Contents']]
    
    print(f"✓ Found {len(files)} files:")
    for file in files:
        size = next(obj['Size'] for obj in response['Contents'] if obj['Key'] == file)
        print(f"  - {file.split('/')[-1]}: {size:,} bytes")
    
    # Check for required files
    required = ['scheme.json', 'explanation.txt', 'poster.png', 'audio.mp3', 'video.mp4']
    found = {req: any(req in f for f in files) for req in required}
    
    print()
    print("Required files:")
    for req, exists in found.items():
        status = "✓" if exists else "❌"
        print(f"  {status} {req}")
    
    if all(found.values()):
        print()
        print("✓ Job completed successfully!")
        sys.exit(0)
    else:
        print()
        print("❌ Job incomplete - missing files")
        sys.exit(1)
        
except Exception as e:
    print(f"❌ Error: {e}")
    sys.exit(1)
