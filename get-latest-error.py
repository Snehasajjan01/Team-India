#!/usr/bin/env python3
"""Get the latest error from ProcessorFunction logs"""

import boto3
from datetime import datetime, timedelta

logs_client = boto3.client('logs', region_name='us-east-1')
log_group = '/aws/lambda/ai-bharat-stack-prod-ProcessorFunction'

print("=" * 80)
print("LATEST PROCESSOR ERROR")
print("=" * 80)

try:
    # Get logs from last 10 minutes
    start_time = int((datetime.now() - timedelta(minutes=10)).timestamp() * 1000)
    
    response = logs_client.filter_log_events(
        logGroupName=log_group,
        startTime=start_time,
        limit=200
    )
    
    if not response.get('events'):
        print("\n[INFO] No logs found in the last 10 minutes")
        exit(0)
    
    # Find the error
    for event in response['events']:
        message = event['message'].strip()
        if 'ERROR' in message or 'Error' in message or 'Failed' in message or 'font' in message.lower():
            timestamp = datetime.fromtimestamp(event['timestamp'] / 1000)
            print(f"\n[{timestamp}] {message}")
    
    print("\n" + "=" * 80)
    
except Exception as e:
    print(f"\n[ERROR] {str(e)}")
    import traceback
    traceback.print_exc()
