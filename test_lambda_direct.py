"""
Test Lambda function directly using AWS SDK
"""
import boto3
import json
import base64

# Initialize Lambda client
lambda_client = boto3.client('lambda', region_name='us-east-1')

print("="*60)
print("Direct Lambda Function Test")
print("="*60)

# Create a minimal test PDF (just PDF header)
minimal_pdf = b'%PDF-1.4\n%\xe2\xe3\xcf\xd3\n'
pdf_base64 = base64.b64encode(minimal_pdf).decode('utf-8')

# Create test event
event = {
    'body': json.dumps({
        'pdf_base64': pdf_base64,
        'language': 'en',
        'filename': 'test.pdf'
    }),
    'headers': {
        'Content-Type': 'application/json'
    }
}

print("\n1. Testing Upload Lambda directly...")
print(f"   Function: ai-bharat-upload-dev-781694646599-us-east-1")

try:
    response = lambda_client.invoke(
        FunctionName='ai-bharat-upload-dev-781694646599-us-east-1',
        InvocationType='RequestResponse',
        Payload=json.dumps(event)
    )
    
    # Parse response
    payload = json.loads(response['Payload'].read())
    print(f"   Status Code: {response['StatusCode']}")
    print(f"   Response:")
    print(json.dumps(payload, indent=2))
    
except Exception as e:
    print(f"   Error: {e}")

print("\n" + "="*60)
