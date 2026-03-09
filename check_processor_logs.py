import boto3
from datetime import datetime

print("=" * 60)
print("Checking Processor Lambda Logs")
print("=" * 60)

logs_client = boto3.client('logs', region_name='us-east-1')

# Log group name
log_group = '/aws/lambda/ai-bharat-processor-dev-781694646599-us-east-1'

try:
    # Get log streams from the last 10 minutes
    response = logs_client.describe_log_streams(
        logGroupName=log_group,
        orderBy='LastEventTime',
        descending=True,
        limit=5
    )
    
    if not response['logStreams']:
        print("\nNo log streams found - Lambda hasn't been invoked yet")
        print("\nThis means the SQS trigger isn't working.")
        print("Possible causes:")
        print("1. SQS queue has no messages")
        print("2. Lambda doesn't have permission to read from SQS")
        print("3. Event source mapping is not configured")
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
                limit=100,
                startFromHead=False
            )
            
            for event in events_response['events']:
                timestamp = datetime.fromtimestamp(event['timestamp']/1000).strftime('%Y-%m-%d %H:%M:%S')
                message = event['message'].strip()
                print(f"[{timestamp}] {message}")
            
            print()

except logs_client.exceptions.ResourceNotFoundException:
    print("\n✗ Log group not found (Lambda hasn't been invoked yet)")
    print("\nThis means the SQS trigger isn't working.")
    print("Possible causes:")
    print("1. SQS queue has no messages")
    print("2. Lambda doesn't have permission to read from SQS")
    print("3. Event source mapping is not configured")
except Exception as e:
    print(f"\n✗ Error: {e}")

print("\n" + "=" * 60)
print("Checking SQS Queue")
print("=" * 60)

sqs_client = boto3.client('sqs', region_name='us-east-1')

try:
    # Get queue URL
    queue_name = 'ai-bharat-processing-dev'
    response = sqs_client.get_queue_url(QueueName=queue_name)
    queue_url = response['QueueUrl']
    
    # Get queue attributes
    attrs = sqs_client.get_queue_attributes(
        QueueUrl=queue_url,
        AttributeNames=['ApproximateNumberOfMessages', 'ApproximateNumberOfMessagesNotVisible']
    )
    
    visible = attrs['Attributes'].get('ApproximateNumberOfMessages', '0')
    in_flight = attrs['Attributes'].get('ApproximateNumberOfMessagesNotVisible', '0')
    
    print(f"\nQueue: {queue_name}")
    print(f"Messages available: {visible}")
    print(f"Messages in flight: {in_flight}")
    
    if int(visible) > 0:
        print("\n✓ Messages are in the queue but not being processed")
        print("  This indicates the Lambda trigger is not configured correctly")
    elif int(in_flight) > 0:
        print("\n⚠ Messages are being processed")
    else:
        print("\n✗ No messages in queue")
        print("  The upload Lambda may not be sending messages to SQS")
        
except Exception as e:
    print(f"\n✗ Error checking SQS: {e}")

print("=" * 60)
