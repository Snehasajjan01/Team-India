#!/usr/bin/env python3
"""
Check processor Lambda logs for a specific job ID
"""
import boto3
import sys
from datetime import datetime, timedelta

if len(sys.argv) < 2:
    print("Usage: python check-processor-logs-for-job.py <job_id>")
    sys.exit(1)

job_id = sys.argv[1]

logs = boto3.client('logs', region_name='us-east-1')
log_group = '/aws/lambda/ai-bharat-stack-prod-ProcessorFunction-iqKJXxqxqxqx'

# Get the actual log group name
try:
    response = logs.describe_log_groups(logGroupNamePrefix='/aws/lambda/ai-bharat-stack-prod-ProcessorFunction')
    if response['logGroups']:
        log_group = response['logGroups'][0]['logGroupName']
        print(f"Using log group: {log_group}")
    else:
        print("Could not find processor log group")
        sys.exit(1)
except Exception as e:
    print(f"Error finding log group: {e}")
    sys.exit(1)

# Search for logs containing the job ID
start_time = int((datetime.now() - timedelta(minutes=30)).timestamp() * 1000)
end_time = int(datetime.now().timestamp() * 1000)

print(f"\nSearching for job {job_id} in last 30 minutes...")
print("=" * 80)

try:
    response = logs.filter_log_events(
        logGroupName=log_group,
        startTime=start_time,
        endTime=end_time,
        filterPattern=job_id
    )
    
    events = response.get('events', [])
    
    if not events:
        print(f"No logs found for job {job_id}")
        print("\nTrying to find recent errors...")
        
        # Try to find recent errors
        response = logs.filter_log_events(
            logGroupName=log_group,
            startTime=start_time,
            endTime=end_time,
            filterPattern='ERROR'
        )
        
        events = response.get('events', [])[:10]  # Last 10 errors
        
        if events:
            print(f"\nFound {len(events)} recent errors:")
            for event in events:
                timestamp = datetime.fromtimestamp(event['timestamp'] / 1000)
                print(f"\n[{timestamp}]")
                print(event['message'])
        else:
            print("No recent errors found")
    else:
        print(f"\nFound {len(events)} log entries for job {job_id}:\n")
        for event in events:
            timestamp = datetime.fromtimestamp(event['timestamp'] / 1000)
            print(f"[{timestamp}]")
            print(event['message'])
            print()
            
except Exception as e:
    print(f"Error reading logs: {e}")
    sys.exit(1)
