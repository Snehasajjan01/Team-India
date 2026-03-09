#!/usr/bin/env python3
"""Check Lambda function configuration and event source mappings"""
import boto3
import json

def check_lambda_config():
    lambda_client = boto3.client('lambda', region_name='us-east-1')
    
    function_name = 'ai-bharat-processor-dev-781694646599-us-east-1'
    
    print("=" * 60)
    print("Lambda Function Configuration")
    print("=" * 60)
    
    try:
        # Get function configuration
        response = lambda_client.get_function(FunctionName=function_name)
        config = response['Configuration']
        
        print(f"\nFunction: {config['FunctionName']}")
        print(f"Runtime: {config['Runtime']}")
        print(f"Handler: {config['Handler']}")
        print(f"Timeout: {config['Timeout']}s")
        print(f"Memory: {config['MemorySize']}MB")
        print(f"Last Modified: {config['LastModified']}")
        print(f"State: {config['State']}")
        print(f"Last Update Status: {config['LastUpdateStatus']}")
        
        # Get event source mappings (SQS triggers)
        print("\n" + "=" * 60)
        print("Event Source Mappings (SQS Triggers)")
        print("=" * 60)
        
        mappings = lambda_client.list_event_source_mappings(
            FunctionName=function_name
        )
        
        if not mappings['EventSourceMappings']:
            print("\n✗ No event source mappings found!")
            print("The Lambda function is not connected to the SQS queue.")
            print("\nThis is why messages aren't being processed.")
            print("\nTo fix this, you need to:")
            print("1. Redeploy the SAM template with Docker installed, OR")
            print("2. Manually create the event source mapping using AWS CLI")
        else:
            for mapping in mappings['EventSourceMappings']:
                print(f"\nUUID: {mapping['UUID']}")
                print(f"Event Source ARN: {mapping['EventSourceArn']}")
                print(f"State: {mapping['State']}")
                print(f"Batch Size: {mapping['BatchSize']}")
                print(f"Last Modified: {mapping['LastModified']}")
                
                if mapping['State'] != 'Enabled':
                    print(f"\n⚠ Warning: Mapping is {mapping['State']}, not Enabled!")
        
    except Exception as e:
        print(f"\nError: {e}")

if __name__ == "__main__":
    check_lambda_config()
