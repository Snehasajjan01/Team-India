#!/usr/bin/env python3
"""Test processor with the actual queued job"""
import boto3
import json

lambda_client = boto3.client('lambda', region_name='us-east-1')

# Use the actual job ID from the test
test_event = {
    "Records": [{
        "messageId": "test",
        "receiptHandle": "test",
        "body": json.dumps({
            "job_id": "fe2bf997-871c-4260-ae3e-41c91589313e",
            "pdf_s3_key": "input/fe2bf997-871c-4260-ae3e-41c91589313e.pdf",
            "language": "en"
        }),
        "attributes": {},
        "messageAttributes": {},
        "md5OfBody": "test",
        "eventSource": "aws:sqs",
        "eventSourceARN": "arn:aws:sqs:us-east-1:781694646599:ai-bharat-processing-dev",
        "awsRegion": "us-east-1"
    }]
}

print("Testing Processor Lambda...")
print("Job ID: fe2bf997-871c-4260-ae3e-41c91589313e")

response = lambda_client.invoke(
    FunctionName='ai-bharat-processor-dev-781694646599-us-east-1',
    InvocationType='RequestResponse',
    Payload=json.dumps(test_event)
)

print(f"\nStatus: {response['StatusCode']}")

if 'FunctionError' in response:
    print(f"ERROR: {response['FunctionError']}")

payload = json.loads(response['Payload'].read())
print(f"\nResponse:\n{json.dumps(payload, indent=2)}")
