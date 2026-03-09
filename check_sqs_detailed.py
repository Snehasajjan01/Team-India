#!/usr/bin/env python3
"""Check SQS queue in detail"""
import boto3
import json

def check_sqs():
    sqs = boto3.client('sqs', region_name='us-east-1')
    
    queue_url = 'https://sqs.us-east-1.amazonaws.com/781694646599/ai-bharat-processing-dev'
    
    print("=" * 60)
    print("SQS Queue Detailed Status")
    print("=" * 60)
    
    try:
        # Get all queue attributes
        attrs = sqs.get_queue_attributes(
            QueueUrl=queue_url,
            AttributeNames=['All']
        )
        
        attributes = attrs['Attributes']
        
        print(f"\nQueue: ai-bharat-processing-dev")
        print(f"Messages available: {attributes.get('ApproximateNumberOfMessages', 0)}")
        print(f"Messages in flight: {attributes.get('ApproximateNumberOfMessagesNotVisible', 0)}")
        print(f"Messages delayed: {attributes.get('ApproximateNumberOfMessagesDelayed', 0)}")
        print(f"\nVisibility Timeout: {attributes.get('VisibilityTimeout', 'N/A')}s")
        print(f"Message Retention: {attributes.get('MessageRetentionPeriod', 'N/A')}s")
        print(f"Receive Wait Time: {attributes.get('ReceiveMessageWaitTimeSeconds', 'N/A')}s")
        
        # Try to receive a message (without deleting it)
        print("\n" + "=" * 60)
        print("Attempting to peek at messages...")
        print("=" * 60)
        
        response = sqs.receive_message(
            QueueUrl=queue_url,
            MaxNumberOfMessages=1,
            WaitTimeSeconds=2,
            AttributeNames=['All']
        )
        
        if 'Messages' in response:
            print(f"\n✓ Found {len(response['Messages'])} message(s)")
            for msg in response['Messages']:
                print(f"\nMessage ID: {msg['MessageId']}")
                print(f"Receipt Handle: {msg['ReceiptHandle'][:50]}...")
                print(f"Body: {msg['Body'][:200]}...")
                print(f"Approximate Receive Count: {msg['Attributes'].get('ApproximateReceiveCount', 'N/A')}")
        else:
            print("\nNo messages available to receive")
            print("(Messages might be in flight or the queue is empty)")
        
    except Exception as e:
        print(f"\nError: {e}")

if __name__ == "__main__":
    check_sqs()
