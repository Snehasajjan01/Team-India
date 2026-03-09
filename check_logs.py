"""
Check CloudWatch logs for Lambda functions
"""
import boto3
from datetime import datetime, timedelta

# Initialize CloudWatch Logs client
logs_client = boto3.client('logs', region_name='us-east-1')

def get_recent_logs(log_group: str, minutes: int = 10):
    """Get recent logs from a log group"""
    print(f"\nLogs from: {log_group}")
    print("-" * 60)
    
    try:
        # Get log streams
        streams_response = logs_client.describe_log_streams(
            logGroupName=log_group,
            orderBy='LastEventTime',
            descending=True,
            limit=5
        )
        
        if not streams_response['logStreams']:
            print("No log streams found")
            return
        
        # Get events from the most recent stream
        stream_name = streams_response['logStreams'][0]['logStreamName']
        
        # Calculate time range
        end_time = int(datetime.now().timestamp() * 1000)
        start_time = int((datetime.now() - timedelta(minutes=minutes)).timestamp() * 1000)
        
        # Get log events
        events_response = logs_client.get_log_events(
            logGroupName=log_group,
            logStreamName=stream_name,
            startTime=start_time,
            endTime=end_time,
            limit=50
        )
        
        events = events_response['events']
        
        if not events:
            print(f"No events in last {minutes} minutes")
            return
        
        print(f"Found {len(events)} events:")
        for event in events[-20:]:  # Show last 20 events
            timestamp = datetime.fromtimestamp(event['timestamp'] / 1000)
            message = event['message'].strip()
            print(f"[{timestamp.strftime('%H:%M:%S')}] {message}")
            
    except logs_client.exceptions.ResourceNotFoundException:
        print(f"Log group not found (no invocations yet)")
    except Exception as e:
        print(f"Error: {e}")

print("="*60)
print("CloudWatch Logs Check")
print("="*60)

# Check Upload Lambda logs
get_recent_logs('/aws/lambda/ai-bharat-upload-dev-781694646599-us-east-1', minutes=30)

# Check Processor Lambda logs
get_recent_logs('/aws/lambda/ai-bharat-processor-dev-781694646599-us-east-1', minutes=30)

# Check Status Lambda logs
get_recent_logs('/aws/lambda/ai-bharat-status-dev-781694646599-us-east-1', minutes=30)

print("\n" + "="*60)
