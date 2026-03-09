"""
Multilingual Pipeline End-to-End Testing Script

Tests the complete pipeline for all 7 supported languages:
- English (en), Hindi (hi), Marathi (mr), Kannada (kn)
- Tamil (ta), Telugu (te), Malayalam (ml)

For each language:
1. Upload sample PDF
2. Wait for processing
3. Verify all 5 outputs exist
4. Validate audio duration >= 60 seconds
5. Validate file sizes and content
"""

import boto3
import json
import time
import os
from datetime import datetime
from io import BytesIO
from mutagen.mp3 import MP3

# Initialize AWS clients
cf_client = boto3.client('cloudformation', region_name='us-east-1')
s3_client = boto3.client('s3', region_name='us-east-1')
sts_client = boto3.client('sts')

# Get account ID
account_id = sts_client.get_caller_identity()['Account']

# Languages to test
LANGUAGES = [
    ('en', 'English'),
    ('hi', 'Hindi'),
    ('mr', 'Marathi'),
    ('kn', 'Kannada'),
    ('ta', 'Tamil'),
    ('te', 'Telugu'),
    ('ml', 'Malayalam')
]

# Required output files
REQUIRED_FILES = [
    'scheme.json',
    'explanation.txt',
    'poster.png',
    'audio.mp3',
    'video.mp4'
]

# Minimum audio duration (seconds)
MIN_AUDIO_DURATION = 60


def get_stack_outputs():
    """Get API endpoint and bucket names from CloudFormation"""
    try:
        response = cf_client.describe_stacks(StackName='ai-bharat-stack-prod')
        outputs = response['Stacks'][0]['Outputs']
        
        result = {}
        for output in outputs:
            result[output['OutputKey']] = output['OutputValue']
        
        return result
    except Exception as e:
        print(f"ERROR: Could not get stack outputs: {e}")
        exit(1)


def create_sample_pdf():
    """Create a minimal sample PDF for testing"""
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import letter
    
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    
    # Add sample text
    c.drawString(100, 750, "Government Scheme Information")
    c.drawString(100, 730, "")
    c.drawString(100, 710, "This is a test document for the AI Bharat multilingual pipeline.")
    c.drawString(100, 690, "")
    c.drawString(100, 670, "Scheme Name: Digital India Initiative")
    c.drawString(100, 650, "")
    c.drawString(100, 630, "Description:")
    c.drawString(100, 610, "This scheme aims to transform India into a digitally empowered")
    c.drawString(100, 590, "society and knowledge economy. It focuses on providing digital")
    c.drawString(100, 570, "infrastructure, digital literacy, and digital services to citizens.")
    c.drawString(100, 550, "")
    c.drawString(100, 530, "Benefits:")
    c.drawString(100, 510, "- Access to government services online")
    c.drawString(100, 490, "- Digital literacy programs")
    c.drawString(100, 470, "- Improved connectivity in rural areas")
    c.drawString(100, 450, "")
    c.drawString(100, 430, "Eligibility: All Indian citizens")
    c.drawString(100, 410, "")
    c.drawString(100, 390, "How to Apply: Visit the official website or nearest CSC center")
    
    c.save()
    buffer.seek(0)
    return buffer.read()


def upload_pdf(api_endpoint, pdf_bytes, language):
    """Upload PDF using the 3-step process"""
    import requests
    
    try:
        # Step 1: Get presigned URL
        response = requests.get(
            api_endpoint,
            params={'language': language, 'filename': 'test.pdf'},
            timeout=30
        )
        
        if response.status_code != 200:
            error_data = response.json() if response.headers.get('content-type') == 'application/json' else {}
            return None, f"Presigned URL failed: {error_data.get('error', {}).get('message', response.text)}"
        
        data = response.json()
        job_id = data['job_id']
        upload_url = data['upload_url']
        pdf_s3_key = data['pdf_s3_key']
        
        # Step 2: Upload to S3
        s3_response = requests.put(
            upload_url,
            data=pdf_bytes,
            headers={'Content-Type': 'application/pdf'},
            timeout=60
        )
        
        if s3_response.status_code != 200:
            return None, f"S3 upload failed: HTTP {s3_response.status_code}"
        
        # Step 3: Create job
        complete_response = requests.post(
            api_endpoint,
            json={'job_id': job_id, 'pdf_s3_key': pdf_s3_key, 'language': language},
            headers={'Content-Type': 'application/json'},
            timeout=30
        )
        
        if complete_response.status_code != 200:
            error_data = complete_response.json() if complete_response.headers.get('content-type') == 'application/json' else {}
            return None, f"Job creation failed: {error_data.get('error', {}).get('message', complete_response.text)}"
        
        return job_id, None
        
    except Exception as e:
        return None, f"Upload error: {str(e)}"


def wait_for_completion(status_endpoint, job_id, timeout=300):
    """Wait for job to complete (max 5 minutes)"""
    import requests
    
    start_time = time.time()
    
    while time.time() - start_time < timeout:
        try:
            response = requests.get(f"{status_endpoint}/{job_id}", timeout=30)
            
            if response.status_code != 200:
                return False, "Status check failed"
            
            data = response.json()
            status = data.get('status')
            
            if status == 'completed':
                return True, None
            elif status == 'failed':
                error_msg = data.get('error_message', 'Unknown error')
                return False, f"Processing failed: {error_msg}"
            
            # Still processing, wait
            time.sleep(5)
            
        except Exception as e:
            return False, f"Status check error: {str(e)}"
    
    return False, "Timeout waiting for completion"


def verify_outputs(output_bucket, job_id):
    """Verify all output files exist and validate them"""
    results = {
        'files_exist': {},
        'audio_duration': None,
        'poster_size': None,
        'explanation_length': None,
        'errors': []
    }
    
    # Check each required file
    for filename in REQUIRED_FILES:
        s3_key = f"output/{job_id}/{filename}"
        
        try:
            response = s3_client.head_object(Bucket=output_bucket, Key=s3_key)
            file_size = response['ContentLength']
            results['files_exist'][filename] = True
            
            # Download and validate specific files
            if filename == 'audio.mp3':
                # Download audio and check duration
                try:
                    audio_obj = s3_client.get_object(Bucket=output_bucket, Key=s3_key)
                    audio_bytes = audio_obj['Body'].read()
                    
                    # Save temporarily to check duration
                    temp_file = f'/tmp/{job_id}_audio.mp3'
                    with open(temp_file, 'wb') as f:
                        f.write(audio_bytes)
                    
                    # Get duration using mutagen
                    audio = MP3(temp_file)
                    results['audio_duration'] = audio.info.length
                    
                    # Clean up
                    os.remove(temp_file)
                    
                    if results['audio_duration'] < MIN_AUDIO_DURATION:
                        results['errors'].append(f"Audio too short: {results['audio_duration']:.1f}s (min: {MIN_AUDIO_DURATION}s)")
                        
                except Exception as e:
                    results['errors'].append(f"Audio validation error: {str(e)}")
            
            elif filename == 'poster.png':
                results['poster_size'] = file_size
                if file_size == 0:
                    results['errors'].append("Poster file is empty")
            
            elif filename == 'explanation.txt':
                try:
                    text_obj = s3_client.get_object(Bucket=output_bucket, Key=s3_key)
                    text_content = text_obj['Body'].read().decode('utf-8')
                    results['explanation_length'] = len(text_content.strip())
                    
                    if results['explanation_length'] == 0:
                        results['errors'].append("Explanation text is empty")
                        
                except Exception as e:
                    results['errors'].append(f"Explanation validation error: {str(e)}")
            
        except s3_client.exceptions.NoSuchKey:
            results['files_exist'][filename] = False
            results['errors'].append(f"Missing file: {filename}")
        except Exception as e:
            results['files_exist'][filename] = False
            results['errors'].append(f"Error checking {filename}: {str(e)}")
    
    return results


def test_language(api_endpoint, status_endpoint, output_bucket, pdf_bytes, lang_code, lang_name):
    """Test complete pipeline for one language"""
    print(f"Testing {lang_name} ({lang_code})...", end=' ', flush=True)
    
    result = {
        'language': lang_name,
        'code': lang_code,
        'status': 'UNKNOWN',
        'job_id': None,
        'error': None,
        'outputs': None
    }
    
    # Step 1: Upload PDF
    job_id, error = upload_pdf(api_endpoint, pdf_bytes, lang_code)
    
    if error:
        result['status'] = 'FAILED'
        result['error'] = f"Upload Error: {error}"
        print(f"FAILED ({result['error']})")
        return result
    
    result['job_id'] = job_id
    
    # Step 2: Wait for processing
    success, error = wait_for_completion(status_endpoint, job_id)
    
    if not success:
        result['status'] = 'FAILED'
        result['error'] = error
        print(f"FAILED ({error})")
        return result
    
    # Step 3: Verify outputs
    outputs = verify_outputs(output_bucket, job_id)
    result['outputs'] = outputs
    
    # Check for errors
    if outputs['errors']:
        result['status'] = 'FAILED'
        result['error'] = '; '.join(outputs['errors'])
        print(f"FAILED ({result['error']})")
        return result
    
    # Check all files exist
    missing_files = [f for f, exists in outputs['files_exist'].items() if not exists]
    if missing_files:
        result['status'] = 'FAILED'
        result['error'] = f"Missing files: {', '.join(missing_files)}"
        print(f"FAILED ({result['error']})")
        return result
    
    # Success!
    result['status'] = 'SUCCESS'
    duration_str = f"{outputs['audio_duration']:.1f}s" if outputs['audio_duration'] else "N/A"
    print(f"SUCCESS (audio: {duration_str})")
    return result


def main():
    print("=" * 80)
    print("AI BHARAT - MULTILINGUAL PIPELINE END-TO-END TEST")
    print("=" * 80)
    print()
    
    # Get stack outputs
    print("Getting stack configuration...")
    outputs = get_stack_outputs()
    
    api_endpoint = outputs.get('ApiEndpoint')
    status_endpoint = outputs.get('StatusApiEndpoint', '').replace('/{job_id}', '')
    output_bucket = outputs.get('OutputBucketName')
    
    if not all([api_endpoint, status_endpoint, output_bucket]):
        print("ERROR: Missing required stack outputs")
        exit(1)
    
    print(f"  API Endpoint: {api_endpoint}")
    print(f"  Status Endpoint: {status_endpoint}")
    print(f"  Output Bucket: {output_bucket}")
    print()
    
    # Create sample PDF
    print("Creating sample PDF...")
    try:
        pdf_bytes = create_sample_pdf()
        print(f"  PDF created: {len(pdf_bytes)} bytes")
    except Exception as e:
        print(f"  ERROR: Could not create PDF: {e}")
        print("  Install reportlab: pip install reportlab")
        exit(1)
    
    print()
    print("=" * 80)
    print("TESTING ALL LANGUAGES")
    print("=" * 80)
    print()
    
    # Test each language
    results = []
    for lang_code, lang_name in LANGUAGES:
        result = test_language(
            api_endpoint,
            status_endpoint,
            output_bucket,
            pdf_bytes,
            lang_code,
            lang_name
        )
        results.append(result)
        time.sleep(2)  # Brief pause between tests
    
    print()
    print("=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print()
    
    # Count results
    success_count = sum(1 for r in results if r['status'] == 'SUCCESS')
    failed_count = sum(1 for r in results if r['status'] == 'FAILED')
    
    print(f"Total Languages Tested: {len(LANGUAGES)}")
    print(f"  ✓ Success: {success_count}")
    print(f"  ✗ Failed: {failed_count}")
    print()
    
    # Show detailed results
    if success_count > 0:
        print("PASSED:")
        for r in results:
            if r['status'] == 'SUCCESS':
                outputs = r['outputs']
                duration = f"{outputs['audio_duration']:.1f}s" if outputs['audio_duration'] else "N/A"
                poster_kb = f"{outputs['poster_size'] / 1024:.1f}KB" if outputs['poster_size'] else "N/A"
                text_chars = outputs['explanation_length'] if outputs['explanation_length'] else 0
                print(f"  ✓ {r['language']} ({r['code']})")
                print(f"      Job ID: {r['job_id']}")
                print(f"      Audio: {duration}, Poster: {poster_kb}, Text: {text_chars} chars")
    
    if failed_count > 0:
        print()
        print("FAILED:")
        for r in results:
            if r['status'] == 'FAILED':
                print(f"  ✗ {r['language']} ({r['code']})")
                print(f"      Error: {r['error']}")
                if r['job_id']:
                    print(f"      Job ID: {r['job_id']}")
    
    print()
    print("=" * 80)
    
    if success_count == len(LANGUAGES):
        print("🎉 ALL TESTS PASSED!")
        print()
        print("The multilingual pipeline is working correctly for all 7 languages.")
    else:
        print("⚠️  SOME TESTS FAILED")
        print()
        print("Next steps:")
        print("  1. Check CloudWatch logs for failed jobs")
        print("  2. Verify language configuration in Lambda")
        print("  3. Check Polly voice availability")
        print("  4. Review error messages above")
    
    print("=" * 80)
    print()


if __name__ == '__main__':
    # Check dependencies
    try:
        import requests
        from reportlab.pdfgen import canvas
        from mutagen.mp3 import MP3
    except ImportError as e:
        print("ERROR: Missing required dependencies")
        print()
        print("Install with:")
        print("  pip install requests reportlab mutagen")
        print()
        exit(1)
    
    main()
