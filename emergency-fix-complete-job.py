#!/usr/bin/env python3
"""
Emergency fix: Update processor Lambda code directly to add complete_job method
"""
import boto3
import zipfile
import io
import os

lambda_client = boto3.client('lambda', region_name='us-east-1')
function_name = 'ai-bharat-processor-prod-781694646599-us-east-1'

print("=== Emergency Fix: Adding complete_job method ===\n")

# Read the current Lambda code
print("1. Getting current Lambda function code...")
response = lambda_client.get_function(FunctionName=function_name)
code_location = response['Code']['Location']

print(f"2. Code location: {code_location[:100]}...")

# The fix: We need to update the shared layer, not the processor function
# Let's update the processor function's environment to force it to use the new layer

print("\n3. The issue is in the shared layer. We need to redeploy with SAM.")
print("   Run these commands:")
print("   cd AI-for-Bharat/aws-infrastructure")
print("   sam build --use-container false")
print("   sam deploy --config-env prod --no-confirm-changeset")

print("\n=== Manual Fix Required ===")
