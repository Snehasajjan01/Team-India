"""
Test All 7 Languages - Direct API Testing

This script tests the upload API for all 7 supported languages
to identify which ones are actually working vs failing.
"""

import boto3
import json
from datetime import datetime

# Initialize clients
cf_client = boto3.client('cloudformation', region_name='us-east-1')
logs_client = boto3.client('logs', region_name='us-east-1')
dynamodb = boto3.resource('dynamodb', region_name='us-east-1')

print("=" * 80)
print("AI BHARAT - LANGUAGE TESTING DIAGNOSTIC")
print("=" * 80)
print()

# Get API endpoint from CloudFormation
try:
    response = cf_client.describe_stacks(StackName='ai-bharat-stack-prod')
    outputs = response['Stacks'][0]['Outputs']
    
    api_endpoint = None
    for output in outputs:
        if output['OutputKey'] == 'ApiEndpoint':
            api_endpoint = output['OutputValue']
            break
    
    if api_endpoint:
        print(f"API Endpoint: {api_endpoint}")
    else:
        print("ERROR: Could not find API endpoint in stack outputs")
        exit(1)
        
except Exception as e:
    print(f"ERROR: Could not get stack info: {e}")
    exit(1)

print()
print("=" * 80)
print("TESTING LANGUAGE SUPPORT")
print("=" * 80)
print()

# Test each language
languages = [
    ('en', 'English'),
    ('hi', 'Hindi'),
    ('mr', 'Marathi'),
    ('kn', 'Kannada'),
    ('ta', 'Tamil'),
    ('te', 'Telugu'),
    ('ml', 'Malayalam')
]

import requests

results = {}

for code, name in languages:
    print(f"Testing {name} ({code})...")
    
    try:
        # Test presigned URL generation
        response = requests.get(
            api_endpoint,
            params={'language': code, 'filename': 'test.pdf'},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            results[code] = {
                'status': 'SUCCESS',
                'job_id': data.get('job_id'),
                'language': data.get('language'),
                'message': 'Presigned URL generated successfully'
            }
            print(f"  ✓ SUCCESS - Job ID: {data.get('job_id')}")
        else:
            error_data = response.json() if response.headers.get('content-type') == 'application/json' else {}
            results[code] = {
                'status': 'FAILED',
                'http_code': response.status_code,
                'error': error_data.get('error', {}).get('message', response.text),
                'message': f'HTTP {response.status_code}'
            }
            print(f"  ✗ FAILED - HTTP {response.status_code}")
            print(f"    Error: {error_data.get('error', {}).get('message', response.text)}")
    
    except Exception as e:
        results[code] = {
            'status': 'ERROR',
            'error': str(e),
            'message': 'Request failed'
        }
        print(f"  ✗ ERROR - {e}")
    
    print()

print("=" * 80)
print("SUMMARY")
print("=" * 80)
print()

success_count = sum(1 for r in results.values() if r['status'] == 'SUCCESS')
failed_count = sum(1 for r in results.values() if r['status'] == 'FAILED')
error_count = sum(1 for r in results.values() if r['status'] == 'ERROR')

print(f"Total Languages Tested: {len(languages)}")
print(f"  ✓ Success: {success_count}")
print(f"  ✗ Failed: {failed_count}")
print(f"  ⚠ Error: {error_count}")
print()

if success_count == len(languages):
    print("🎉 ALL LANGUAGES WORKING!")
    print()
    print("If you're still seeing failures in the frontend:")
    print("  1. Clear browser cache (Ctrl+Shift+Delete)")
    print("  2. Clear CloudFront cache")
    print("  3. Check browser console for errors")
    print("  4. Verify you're using the correct frontend URL")
else:
    print("⚠️  SOME LANGUAGES FAILING")
    print()
    print("Failed languages:")
    for code, name in languages:
        if results[code]['status'] != 'SUCCESS':
            print(f"  - {name} ({code}): {results[code]['message']}")
    print()
    print("This indicates a backend issue. Check:")
    print("  1. Lambda function logs")
    print("  2. API Gateway configuration")
    print("  3. Language validation in upload handler")

print()
print("=" * 80)
print("RECENT PROCESSOR LOGS")
print("=" * 80)
print()

# Check recent processor logs
try:
    # Get account ID
    sts_client = boto3.client('sts')
    account_id = sts_client.get_caller_identity()['Account']
    
    log_group = f'/aws/lambda/ai-bharat-processor-prod-{account_id}-us-east-1'
    
    # Get recent log events (last 5 minutes)
    from datetime import timedelta
    end_time = datetime.utcnow()
    start_time = end_time - timedelta(minutes=5)
    
    response = logs_client.filter_log_events(
        logGroupName=log_group,
        startTime=int(start_time.timestamp() * 1000),
        endTime=int(end_time.timestamp() * 1000),
        limit=20
    )
    
    events = response.get('events', [])
    
    if events:
        print(f"Found {len(events)} recent log events:\n")
        for event in events[-10:]:  # Show last 10
            message = event['message'].strip()
            if any(keyword in message.lower() for keyword in ['language', 'polly', 'voice', 'error', 'failed']):
                print(f"  {message[:200]}")
    else:
        print("No recent processor logs found.")
        print("This might indicate:")
        print("  - No jobs have been processed recently")
        print("  - Jobs are stuck in the queue")
        print("  - Processor Lambda is not being triggered")

except Exception as e:
    print(f"Could not read processor logs: {e}")

print()
print("=" * 80)
print("NEXT STEPS")
print("=" * 80)
print()

if success_count == len(languages):
    print("✓ Backend API is working for all languages")
    print()
    print("If frontend still shows failures:")
    print("  1. Open browser DevTools (F12)")
    print("  2. Go to Network tab")
    print("  3. Upload a PDF")
    print("  4. Check the /upload request")
    print("  5. Verify language parameter is being sent")
    print("  6. Check for any CORS or network errors")
else:
    print("⚠ Backend API has issues")
    print()
    print("Run these commands to investigate:")
    print("  python check_processor_logs.py")
    print("  python check_upload_logs.py")
    print("  python check_sqs_detailed.py")

print()
