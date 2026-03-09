#!/usr/bin/env python3
"""Check production upload Lambda logs"""

import boto3
import sys
from datetime import datetime, timedelta

def check_logs():
    client = boto3.client('logs', region_name='us-east-1')
    
    # Get account ID
    sts = boto3.client('sts')
    account_id = sts.get_caller_identity()['Account']
    
    log_group = f'/aws/lambda/ai-bharat-upload-prod-{account_id}-us-east-1'
    
    print(f"Checking logs for: {log_group}")
    print("=" * 80)
    
    try:
        # Get logs from last 10 minutes
        end_time = datetime.now()
        start_time = end_time - timedelta(minutes=10)
        
        response = client.filter_log_events(
            logGroupName=log_group,
            startTime=int(start_time.timestamp() * 1000),
            endTime=int(end_time.timestamp() * 1000),
            limit=50
        )
        
        if not response.get('events'):
            print("No recent logs found")
            print("\nTrying to get any recent logs...")
            response = client.filter_log_events(
                logGroupName=log_group,
                limit=20
            )
        
        for event in response.get('events', []):
            timestamp = datetime.fromtimestamp(event['timestamp'] / 1000)
            print(f"[{timestamp}] {event['message']}")
            
    except client.exceptions.ResourceNotFoundException:
        print(f"Log group not found: {log_group}")
        print("\nAvailable log groups:")
        paginator = client.get_paginator('describe_log_groups')
        for page in paginator.paginate(logGroupNamePrefix='/aws/lambda/ai-bharat'):
            for group in page['logGroups']:
                print(f"  - {group['logGroupName']}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    check_logs()
