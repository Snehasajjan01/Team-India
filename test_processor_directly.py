#!/usr/bin/env python3
"""Test Processor Lambda directly with a manual invocation"""
import boto3
import json

def test_processor():
    lambda_client = boto3.client('lambda', region_name='us-east-1')
    
    function_name = 'ai-bharat-processor-dev-781694646599-us-east-1'
    
    # Create a test SQS event
    test_event = {
        "Records": [
            {
                "messageId": "test-message-id",
                "receiptHandle": "test-receipt-handle",
                "body": json.dumps({
                    "job_id": "895a7fb0-0112-463b-864b-b2a6666ac396",
                    "pdf_s3_key": "input/895a7fb0-0112-463b-864b-b2a6666ac396.pdf",
                    "language": "en"
                }),
                "attributes": {
                    "ApproximateReceiveCount": "1",
                    "SentTimestamp": "1234567890",
                    "SenderId": "test-sender",
                    "ApproximateFirstReceiveTimestamp": "1234567890"
                },
                "messageAttributes": {},
                "md5OfBody": "test-md5",
                "eventSource": "aws:sqs",
                "eventSourceARN": "arn:aws:sqs:us-east-1:781694646599:ai-bharat-processing-dev",
                "awsRegion": "us-east-1"
            }
        ]
    }
    
    print("=" * 60)
    print("Testing Processor Lambda Directly")
    print("=" * 60)
    print(f"\nFunction: {function_name}")
    print(f"Job ID: 895a7fb0-0112-463b-864b-b2a6666ac396")
    print("\nInvoking Lambda...")
    
    try:
        response = lambda_client.invoke(
            FunctionName=function_name,
            InvocationType='RequestResponse',
            Payload=json.dumps(test_event)
        )
        
        status_code = response['StatusCode']
        print(f"\nStatus Code: {status_code}")
        
        if 'FunctionError' in response:
            print(f"✗ Function Error: {response['FunctionError']}")
        
        payload = json.loads(response['Payload'].read())
        print(f"\nResponse:")
        print(json.dumps(payload, indent=2))
        
        if status_code == 200 and 'FunctionError' not in response:
            print("\n✓ Lambda executed successfully!")
        else:
            print("\n✗ Lambda execution failed")
            
    except Exception as e:
        print(f"\n✗ Error: {e}")

if __name__ == "__main__":
    test_processor()
