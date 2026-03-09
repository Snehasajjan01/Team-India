#!/usr/bin/env python3
"""Check the very latest processor logs"""
import boto3
from datetime import datetime, timedelta

def check_latest_logs():
    client = boto3.client('logs', region_name='us-east-1')
    
    log_group = '/aws/lambda/ai-bharat-processor-dev-781694646599-us-east-1'
    
    # Get logs from last 5 minutes
    start_time = int((datetime.now() - timedelta(minutes=5)).timestamp() * 1000)
    
    try:
        response = client.filter_log_events(
            logGroupName=log_group,
            startTime=start_time,
            limit=100
        )
        
        print("=" * 60)
        print("Latest Processor Logs (last 5 minutes)")
        print("=" * 60)
        
        if not response['events']:
            print("\nNo logs in the last 5 minutes")
            print("The Lambda function may not have been triggered yet.")
            print("\nSQS message might still be in visibility timeout.")
            print("Wait a few more minutes or purge the queue and resubmit.")
        else:
            print(f"\nFound {len(response['events'])} log events:\n")
            for event in response['events']:
                timestamp = datetime.fromtimestamp(event['timestamp'] / 1000)
                print(f"[{timestamp}] {event['message']}")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_latest_logs()
