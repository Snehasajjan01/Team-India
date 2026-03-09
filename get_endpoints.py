"""
Get the current API endpoints from CloudFormation
"""
import boto3
import json

cf_client = boto3.client('cloudformation', region_name='us-east-1')

print("="*60)
print("Getting API Endpoints from CloudFormation")
print("="*60)

try:
    response = cf_client.describe_stacks(StackName='ai-bharat-stack-dev')
    
    if response['Stacks']:
        stack = response['Stacks'][0]
        outputs = stack.get('Outputs', [])
        
        print("\nStack Outputs:")
        print("-"*60)
        
        endpoints = {}
        for output in outputs:
            key = output['OutputKey']
            value = output['OutputValue']
            description = output.get('Description', '')
            
            print(f"\n{key}:")
            print(f"  {description}")
            print(f"  {value}")
            
            if 'Endpoint' in key or 'Api' in key:
                endpoints[key] = value
        
        # Save to file
        with open('api_endpoints.json', 'w') as f:
            json.dump(endpoints, f, indent=2)
        
        print("\n" + "="*60)
        print("Endpoints saved to: api_endpoints.json")
        print("="*60)
        
        # Extract upload and status URLs
        upload_url = None
        status_url = None
        
        for key, value in endpoints.items():
            if 'upload' in key.lower():
                upload_url = value
            elif 'status' in key.lower():
                status_url = value
        
        if upload_url:
            print(f"\nUpload URL: {upload_url}")
        if status_url:
            print(f"Status URL: {status_url}")
            
except Exception as e:
    print(f"Error: {e}")
