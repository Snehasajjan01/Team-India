import boto3
from datetime import datetime

print("=" * 60)
print("Checking CloudFormation Stack Status")
print("=" * 60)

cf = boto3.client('cloudformation', region_name='us-east-1')

try:
    response = cf.describe_stacks(StackName='ai-bharat-stack-dev')
    stack = response['Stacks'][0]
    
    print(f"\nStack Name: {stack['StackName']}")
    print(f"Status: {stack['StackStatus']}")
    print(f"Last Updated: {stack.get('LastUpdatedTime', stack['CreationTime'])}")
    
    # Get outputs
    print("\n" + "-" * 60)
    print("Stack Outputs:")
    print("-" * 60)
    if 'Outputs' in stack:
        for output in stack['Outputs']:
            print(f"{output['OutputKey']}: {output['OutputValue']}")
    
    # Check recent events
    print("\n" + "-" * 60)
    print("Recent Stack Events (last 10):")
    print("-" * 60)
    events_response = cf.describe_stack_events(StackName='ai-bharat-stack-dev')
    for event in events_response['StackEvents'][:10]:
        timestamp = event['Timestamp'].strftime('%Y-%m-%d %H:%M:%S')
        status = event['ResourceStatus']
        resource = event.get('LogicalResourceId', 'N/A')
        print(f"{timestamp} | {status:25} | {resource}")
        
except Exception as e:
    print(f"✗ Error: {e}")

print("\n" + "=" * 60)
