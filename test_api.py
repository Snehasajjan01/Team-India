"""
Test script for AI Bharat AWS API
"""
import requests
import base64
import time
import json
import boto3

def get_api_endpoints():
    """Fetch current API endpoints from CloudFormation stack"""
    try:
        cf = boto3.client('cloudformation', region_name='us-east-1')
        response = cf.describe_stacks(StackName='ai-bharat-stack-dev')
        stack = response['Stacks'][0]
        
        endpoints = {}
        for output in stack.get('Outputs', []):
            if output['OutputKey'] == 'ApiEndpoint':
                endpoints['upload'] = output['OutputValue']
            elif output['OutputKey'] == 'StatusApiEndpoint':
                endpoints['status'] = output['OutputValue']
        
        return endpoints
    except Exception as e:
        print(f"Warning: Could not fetch endpoints from CloudFormation: {e}")
        return None

# Fetch current endpoints from AWS
endpoints = get_api_endpoints()
if endpoints:
    UPLOAD_URL = endpoints['upload']
    STATUS_URL = endpoints['status']
    print(f"Using endpoints from CloudFormation:")
    print(f"  Upload: {UPLOAD_URL}")
    print(f"  Status: {STATUS_URL}")
else:
    # Fallback to hardcoded endpoints
    UPLOAD_URL = "https://wwyeliaold.execute-api.us-east-1.amazonaws.com/dev/upload"
    STATUS_URL = "https://wwyeliaold.execute-api.us-east-1.amazonaws.com/dev/status/{job_id}"
    print(f"Using fallback endpoints:")
    print(f"  Upload: {UPLOAD_URL}")
    print(f"  Status: {STATUS_URL}")

def test_upload(pdf_path: str, language: str = "en"):
    """Test PDF upload using presigned URL"""
    print(f"\n{'='*60}")
    print(f"Testing PDF Upload: {pdf_path}")
    print(f"Language: {language}")
    print(f"{'='*60}\n")
    
    # Read PDF
    try:
        with open(pdf_path, 'rb') as f:
            pdf_bytes = f.read()
        
        print(f"✓ PDF loaded: {len(pdf_bytes)} bytes")
    except FileNotFoundError:
        print(f"✗ Error: File not found: {pdf_path}")
        return None
    
    # Step 1: Get presigned URL
    print(f"\nStep 1: Getting presigned upload URL...")
    filename = pdf_path.split('/')[-1].split('\\')[-1]
    
    try:
        response = requests.get(
            UPLOAD_URL,
            params={'language': language, 'filename': filename},
            timeout=10
        )
        
        if response.status_code != 200:
            print(f"✗ Failed to get presigned URL: {response.status_code}")
            print(f"  Response: {response.text}")
            return None
        
        data = response.json()
        job_id = data['job_id']
        upload_url = data['upload_url']
        pdf_s3_key = data['pdf_s3_key']
        
        print(f"✓ Got presigned URL")
        print(f"  Job ID: {job_id}")
        
    except Exception as e:
        print(f"✗ Error getting presigned URL: {e}")
        return None
    
    # Step 2: Upload PDF directly to S3
    print(f"\nStep 2: Uploading PDF to S3...")
    
    try:
        response = requests.put(
            upload_url,
            data=pdf_bytes,
            headers={'Content-Type': 'application/pdf'},
            timeout=60
        )
        
        if response.status_code != 200:
            print(f"✗ S3 upload failed: {response.status_code}")
            print(f"  Response: {response.text[:200]}")
            return None
        
        print(f"✓ PDF uploaded to S3")
        
    except Exception as e:
        print(f"✗ Error uploading to S3: {e}")
        return None
    
    # Step 3: Notify API to process the file
    print(f"\nStep 3: Notifying API to process file...")
    
    try:
        response = requests.post(
            UPLOAD_URL,
            json={
                'job_id': job_id,
                'language': language,
                'pdf_s3_key': pdf_s3_key
            },
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Processing started!")
            print(f"  Job ID: {data['job_id']}")
            print(f"  Status: {data['status']}")
            print(f"  Created: {data['created_at']}")
            return job_id
        else:
            print(f"✗ Failed to start processing: {response.status_code}")
            print(f"  Response: {response.text}")
            return None
            
    except Exception as e:
        print(f"✗ Error starting processing: {e}")
        return None


def test_status(job_id: str, max_wait: int = 300):
    """Poll job status until completion"""
    print(f"\n{'='*60}")
    print(f"Polling Job Status: {job_id}")
    print(f"{'='*60}\n")
    
    status_url = STATUS_URL.replace('{job_id}', job_id)
    start_time = time.time()
    
    while True:
        elapsed = int(time.time() - start_time)
        
        if elapsed > max_wait:
            print(f"\n✗ Timeout: Job did not complete in {max_wait} seconds")
            return None
        
        try:
            response = requests.get(status_url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                status = data['status']
                
                print(f"[{elapsed}s] Status: {status}", end='')
                
                if status == 'completed':
                    print(f" ✓")
                    print(f"\n{'='*60}")
                    print(f"Job Completed Successfully!")
                    print(f"{'='*60}\n")
                    
                    if 'processing_time_ms' in data:
                        print(f"Processing time: {data['processing_time_ms']}ms")
                    
                    if 'outputs' in data:
                        print(f"\nGenerated Outputs:")
                        for output_type, url in data['outputs'].items():
                            print(f"  • {output_type}: {url[:80]}...")
                    
                    return data
                    
                elif status == 'failed':
                    print(f" ✗")
                    print(f"\n✗ Job failed: {data.get('error_message', 'Unknown error')}")
                    return None
                    
                else:
                    print()  # New line
                    time.sleep(5)
                    
            elif response.status_code == 404:
                print(f"\n✗ Job not found: {job_id}")
                return None
            else:
                print(f"\n✗ Status check failed: {response.status_code}")
                print(f"  Response: {response.text}")
                time.sleep(5)
                
        except Exception as e:
            print(f"\n✗ Error checking status: {e}")
            time.sleep(5)


def download_outputs(outputs: dict, output_dir: str = "outputs"):
    """Download all generated outputs"""
    import os
    
    print(f"\n{'='*60}")
    print(f"Downloading Outputs")
    print(f"{'='*60}\n")
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    for output_type, url in outputs.items():
        try:
            print(f"Downloading {output_type}...", end=' ')
            response = requests.get(url, timeout=60)
            
            if response.status_code == 200:
                # Determine file extension
                ext_map = {
                    'json': 'json',
                    'text': 'txt',
                    'audio': 'mp3',
                    'poster': 'png',
                    'video': 'mp4'
                }
                ext = ext_map.get(output_type, 'bin')
                
                # Save file
                filepath = os.path.join(output_dir, f"{output_type}.{ext}")
                with open(filepath, 'wb') as f:
                    f.write(response.content)
                
                print(f"✓ Saved to {filepath} ({len(response.content)} bytes)")
            else:
                print(f"✗ Failed: {response.status_code}")
                
        except Exception as e:
            print(f"✗ Error: {e}")
    
    print(f"\n✓ All outputs downloaded to: {output_dir}/")


def main():
    """Main test function"""
    print("\n" + "="*60)
    print("AI Bharat AWS API Test")
    print("="*60)
    
    # Test with the existing PDF
    pdf_path = "AI BHARATH(INDIA)/Scheme.pdf"
    language = "en"  # Change to 'hi', 'kn', 'te', or 'ta' for other languages
    
    # Step 1: Upload PDF
    job_id = test_upload(pdf_path, language)
    
    if not job_id:
        print("\n✗ Upload failed. Exiting.")
        return
    
    # Step 2: Poll status
    result = test_status(job_id, max_wait=300)
    
    if not result:
        print("\n✗ Job did not complete successfully. Exiting.")
        return
    
    # Step 3: Download outputs
    if 'outputs' in result:
        download_outputs(result['outputs'])
    
    print("\n" + "="*60)
    print("Test Completed Successfully! 🎉")
    print("="*60)
    print("\nCheck the 'outputs' folder for generated files:")
    print("  • scheme.json - Structured scheme data")
    print("  • explanation.txt - Plain text explanation")
    print("  • audio.mp3 - Audio narration")
    print("  • poster.png - Visual poster")
    print("  • video.mp4 - Narrated video")
    print()


if __name__ == "__main__":
    main()
