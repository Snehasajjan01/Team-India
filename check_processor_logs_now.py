#!/usr/bin/env python3
"""Check ProcessorFunction logs"""

import boto3
import sys
from datetime import datetime, timedelta

def check_processor_logs():
    """Fetch and display ProcessorFunction logs"""
    
    logs_client = boto3.client('logs', region_name='us-east-1')
    log_group = '/aws/lambda/ai-bharat-stack-prod-ProcessorFunction'
    
    print("=" * 80)
    print("PROCESSOR FUNCTION LOGS (Last 10 minutes)")
    print("=" * 80)
    
    try:
        # Get log streams from last 10 minutes
        start_time = int((datetime.now() - timedelta(minutes=10)).timestamp() * 1000)
        
        response = logs_client.filter_log_events(
            logGroupName=log_group,
            startTime=start_time,
            limit=100
        )
        
        if not response.get('events'):
            print("\n[INFO] No logs found in the last 10 minutes")
            print("\nTry uploading a PDF to trigger the processor:")
            print("https://d2dceuwk5m1y64.cloudfront.net")
            return
        
        print(f"\n[INFO] Found {len(response['events'])} log events\n")
        
        for event in response['events']:
            timestamp = datetime.fromtimestamp(event['timestamp'] / 1000)
            message = event['message'].strip()
            
            # Highlight errors and important messages
            if 'ERROR' in message or 'Error' in message or 'error' in message:
                print(f"[{timestamp}] ❌ {message}")
            elif 'SUCCESS' in message or 'Success' in message:
                print(f"[{timestamp}] ✅ {message}")
            elif 'font' in message.lower():
                print(f"[{timestamp}] 🔤 {message}")
            elif 'poster' in message.lower() or 'video' in message.lower():
                print(f"[{timestamp}] 🎨 {message}")
            else:
                print(f"[{timestamp}] {message}")
        
        print("\n" + "=" * 80)
        
    except Exception as e:
        print(f"\n[ERROR] Failed to fetch logs: {str(e)}")
        sys.exit(1)

if __name__ == '__main__':
    check_processor_logs()
