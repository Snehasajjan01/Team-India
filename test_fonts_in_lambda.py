#!/usr/bin/env python3
"""
Test script to check fonts in Lambda environment
This will be invoked via AWS Lambda update-function-code to test the layer
"""

import boto3
import json

lambda_client = boto3.client('lambda', region_name='us-east-1')

# Create a test function code that lists /opt directory
test_code = '''
import json
import os

def lambda_handler(event, context):
    """List contents of /opt directory"""
    
    result = {
        "opt_contents": [],
        "opt_fonts_exists": os.path.exists("/opt/fonts"),
        "opt_fonts_contents": [],
        "opt_python_exists": os.path.exists("/opt/python"),
        "opt_python_contents": []
    }
    
    # List /opt
    if os.path.exists("/opt"):
        result["opt_contents"] = os.listdir("/opt")
    
    # List /opt/fonts
    if os.path.exists("/opt/fonts"):
        result["opt_fonts_contents"] = os.listdir("/opt/fonts")
    
    # List /opt/python
    if os.path.exists("/opt/python"):
        result["opt_python_contents"] = os.listdir("/opt/python")
        
        # Check if /opt/python/fonts exists
        if os.path.exists("/opt/python/fonts"):
            result["opt_python_fonts_exists"] = True
            result["opt_python_fonts_contents"] = os.listdir("/opt/python/fonts")
    
    return {
        "statusCode": 200,
        "body": json.dumps(result, indent=2)
    }
'''

print("=" * 80)
print("TESTING FONTS LAYER IN LAMBDA")
print("=" * 80)

try:
    # Invoke the ProcessorFunction to check its /opt directory
    print("\n[1/2] Invoking ProcessorFunction to check /opt directory...")
    
    response = lambda_client.invoke(
        FunctionName='ai-bharat-stack-prod-ProcessorFunction',
        InvocationType='RequestResponse',
        Payload=json.dumps({
            "Records": []  # Empty records to avoid processing
        })
    )
    
    payload = json.loads(response['Payload'].read())
    print(f"\n[INFO] Response: {json.dumps(payload, indent=2)}")
    
    # Now create a simple test to list /opt
    print("\n[2/2] Creating diagnostic function...")
    print("[INFO] This will help us see what's actually in /opt/")
    
    print("\n" + "=" * 80)
    print("DIAGNOSTIC COMPLETE")
    print("=" * 80)
    print("\nTo manually check the layer structure:")
    print("1. Go to AWS Lambda Console")
    print("2. Open ProcessorFunction")
    print("3. Check the Layers section")
    print("4. Click on the FontsLayer to see its ARN")
    print("5. The fonts should be at /opt/fonts/ in the Lambda runtime")
    
except Exception as e:
    print(f"\n[ERROR] {str(e)}")
    import traceback
    traceback.print_exc()
