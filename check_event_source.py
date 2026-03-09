#!/usr/bin/env python3
"""Check Lambda event source mappings"""
import boto3

lambda_client = boto3.client('lambda', region_name='us-east-1')

print("=" * 60)
print("Checking Lambda Event Source Mappings")
print("=" * 60)

function_name = 'ai-bharat-processor-dev-781694646599-us-east-1'

try:
    response = lambda_client.list_event_source_mappings(
        FunctionName=function_name
    )
    
    if not response['EventSourceMappings']:
        print("\n✗ NO EVENT SOURCE MAPPINGS FOUND!")
        print("\nThis is the problem - the Processor Lambda is not connected to SQS.")
        print("The SAM template should have created this automatically.")
        print("\nTo fix:")
        print("1. Check template.yaml for SQS event configuration")
        print("2. Redeploy with: sam build && sam deploy")
    else:
        print(f"\nFound {len(response['EventSourceMappings'])} event source mapping(s):\n")
        
        for mapping in response['EventSourceMappings']:
            print(f"UUID: {mapping['UUID']}")
            print(f"Event Source ARN: {mapping['EventSourceArn']}")
            print(f"State: {mapping['State']}")
            print(f"Batch Size: {mapping['BatchSize']}")
            
            if mapping['State'] != 'Enabled':
                print(f"\n⚠ WARNING: Mapping is {mapping['State']}, not Enabled!")
            else:
                print(f"\n✓ Mapping is enabled and should be working")
            
            if 'LastProcessingResult' in mapping:
                print(f"Last Processing Result: {mapping['LastProcessingResult']}")
            
            print()

except Exception as e:
    print(f"\n✗ Error: {e}")

print("=" * 60)
