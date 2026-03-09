#!/usr/bin/env python3
"""Check Status Lambda logs"""
import boto3
from datetime import datetime

logs_client = boto3.client('logs', region_name='us-east-1')
log_group = '/aws/lambda/ai-bharat-status-dev-781694646599-us-east-1'

print("=" * 60)
print("Checking Status Lambda Logs")
print("=" * 60)

try:
    response = logs_client.describe_log_streams(
        logGroupName=log_group,
        orderBy='LastEventTime',
        descending=True,
        limit=1
    )
    
    if not response['logStreams']:
        print("\nNo log streams found")
    else:
        stream = response['logStreams'][0]
        stream_name = stream['logStreamName']
        
        print(f"\nLast invocation: {datetime.fromtimestamp(stream['lastEventTimestamp']/1000)}")
        print(f"Log stream: {stream_name}\n")
        
        events_response = logs_client.get_log_events(
            logGroupName=log_group,
            logStreamName=stream_name,
            limit=50,
            startFromHead=False
        )
        
        for event in events_response['events'][-20:]:
            timestamp = datetime.fromtimestamp(event['timestamp']/1000).strftime('%H:%M:%S')
            message = event['message'].strip()
            print(f"[{timestamp}] {message}")
        
except Exception as e:
    print(f"\nError: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
