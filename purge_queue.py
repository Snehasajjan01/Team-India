#!/usr/bin/env python3
"""Purge SQS queue to clear stuck messages"""
import boto3

def purge_queue():
    sqs = boto3.client('sqs', region_name='us-east-1')
    
    queue_url = 'https://sqs.us-east-1.amazonaws.com/781694646599/ai-bharat-processing-dev'
    
    print("=" * 60)
    print("Purging SQS Queue")
    print("=" * 60)
    
    try:
        # Get queue attributes before purge
        attrs = sqs.get_queue_attributes(
            QueueUrl=queue_url,
            AttributeNames=['ApproximateNumberOfMessages', 'ApproximateNumberOfMessagesNotVisible']
        )
        
        print(f"\nBefore purge:")
        print(f"  Messages available: {attrs['Attributes'].get('ApproximateNumberOfMessages', 0)}")
        print(f"  Messages in flight: {attrs['Attributes'].get('ApproximateNumberOfMessagesNotVisible', 0)}")
        
        # Purge queue
        print(f"\nPurging queue...")
        sqs.purge_queue(QueueUrl=queue_url)
        print("✓ Queue purged successfully!")
        
        print("\nNote: It may take up to 60 seconds for the purge to complete.")
        print("After purging, you can submit a new test job.")
        
    except Exception as e:
        print(f"\nError: {e}")
        if "PurgeQueueInProgress" in str(e):
            print("\nA purge is already in progress. Wait 60 seconds and try again.")

if __name__ == "__main__":
    purge_queue()
