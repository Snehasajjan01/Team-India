import boto3
from datetime import datetime, timedelta

print("=" * 60)
print("Checking Upload Lambda Logs")
print("=" * 60)

logs_client = boto3.client('logs', region_name='us-east-1')

# Log group name
log_group = '/aws/lambda/ai-bharat-upload-dev-781694646599-us-east-1'

try:
    # Get log streams from the last 10 minutes
    response = logs_client.describe_log_streams(
        logGroupName=log_group,
        orderBy='LastEventTime',
        descending=True,
        limit=5
    )
    
    if not response['logStreams']:
        print("\nNo log streams found")
    else:
        print(f"\nFound {len(response['logStreams'])} recent log streams\n")
        
        for stream in response['logStreams']:
            stream_name = stream['logStreamName']
            print(f"\n{'='*60}")
            print(f"Log Stream: {stream_name}")
            print(f"Last Event: {datetime.fromtimestamp(stream['lastEventTimestamp']/1000)}")
            print(f"{'='*60}\n")
            
            # Get log events
            events_response = logs_client.get_log_events(
                logGroupName=log_group,
                logStreamName=stream_name,
                limit=50,
                startFromHead=False
            )
            
            for event in events_response['events']:
                timestamp = datetime.fromtimestamp(event['timestamp']/1000).strftime('%Y-%m-%d %H:%M:%S')
                message = event['message'].strip()
                print(f"[{timestamp}] {message}")
            
            print()

except logs_client.exceptions.ResourceNotFoundException:
    print("\n✗ Log group not found (Lambda hasn't been invoked yet)")
except Exception as e:
    print(f"\n✗ Error: {e}")

print("=" * 60)
