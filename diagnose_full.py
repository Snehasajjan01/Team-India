#!/usr/bin/env python3
"""Comprehensive diagnostic for AI Bharat deployment"""
import boto3
from datetime import datetime
import json

def check_event_source_mapping():
    """Check if Lambda is connected to SQS"""
    print("\n" + "=" * 60)
    print("1. CHECKING EVENT SOURCE MAPPING")
    print("=" * 60)
    
    lambda_client = boto3.client('lambda', region_name='us-east-1')
    function_name = 'ai-bharat-processor-dev-781694646599-us-east-1'
    
    try:
        response = lambda_client.list_event_source_mappings(
            FunctionName=function_name
        )
        
        if not response['EventSourceMappings']:
            print("\n✗ CRITICAL: NO EVENT SOURCE MAPPINGS FOUND!")
            print("   The Processor Lambda is NOT connected to SQS.")
            print("   This is why jobs stay in 'queued' status.")
            return False
        else:
            print(f"\n✓ Found {len(response['EventSourceMappings'])} mapping(s)")
            
            for mapping in response['EventSourceMappings']:
                print(f"\n   UUID: {mapping['UUID']}")
                print(f"   Event Source: {mapping['EventSourceArn']}")
                print(f"   State: {mapping['State']}")
                print(f"   Batch Size: {mapping['BatchSize']}")
                
                if mapping['State'] != 'Enabled':
                    print(f"\n   ✗ WARNING: Mapping is {mapping['State']}, not Enabled!")
                    return False
                else:
                    print(f"   ✓ Mapping is Enabled")
                
                if 'LastProcessingResult' in mapping:
                    result = mapping['LastProcessingResult']
                    print(f"   Last Result: {result}")
                    if result != 'OK':
                        print(f"   ✗ Processing errors detected!")
                        return False
            
            return True
            
    except Exception as e:
        print(f"\n✗ Error: {e}")
        return False


def check_sqs_queue():
    """Check SQS queue status"""
    print("\n" + "=" * 60)
    print("2. CHECKING SQS QUEUE")
    print("=" * 60)
    
    sqs_client = boto3.client('sqs', region_name='us-east-1')
    
    try:
        queue_name = 'ai-bharat-processing-dev'
        response = sqs_client.get_queue_url(QueueName=queue_name)
        queue_url = response['QueueUrl']
        
        attrs = sqs_client.get_queue_attributes(
            QueueUrl=queue_url,
            AttributeNames=['All']
        )
        
        visible = int(attrs['Attributes'].get('ApproximateNumberOfMessages', '0'))
        in_flight = int(attrs['Attributes'].get('ApproximateNumberOfMessagesNotVisible', '0'))
        
        print(f"\n   Queue: {queue_name}")
        print(f"   Messages available: {visible}")
        print(f"   Messages in flight: {in_flight}")
        
        if visible > 0:
            print(f"\n   ⚠ {visible} message(s) waiting to be processed")
            return 'has_messages'
        elif in_flight > 0:
            print(f"\n   ⚠ {in_flight} message(s) currently being processed")
            return 'processing'
        else:
            print(f"\n   ✓ Queue is empty")
            return 'empty'
            
    except Exception as e:
        print(f"\n✗ Error: {e}")
        return 'error'


def check_lambda_logs():
    """Check recent Lambda logs"""
    print("\n" + "=" * 60)
    print("3. CHECKING PROCESSOR LAMBDA LOGS")
    print("=" * 60)
    
    logs_client = boto3.client('logs', region_name='us-east-1')
    log_group = '/aws/lambda/ai-bharat-processor-dev-781694646599-us-east-1'
    
    try:
        response = logs_client.describe_log_streams(
            logGroupName=log_group,
            orderBy='LastEventTime',
            descending=True,
            limit=1
        )
        
        if not response['logStreams']:
            print("\n   ✗ No log streams found")
            print("      Lambda has NEVER been invoked")
            return False
        
        stream = response['logStreams'][0]
        stream_name = stream['logStreamName']
        last_event = datetime.fromtimestamp(stream['lastEventTimestamp']/1000)
        
        print(f"\n   Last invocation: {last_event}")
        print(f"   Log stream: {stream_name}")
        
        # Get recent log events
        events_response = logs_client.get_log_events(
            logGroupName=log_group,
            logStreamName=stream_name,
            limit=50,
            startFromHead=False
        )
        
        print(f"\n   Recent log entries:")
        print(f"   {'-' * 56}")
        
        errors_found = False
        for event in events_response['events'][-10:]:  # Last 10 events
            timestamp = datetime.fromtimestamp(event['timestamp']/1000).strftime('%H:%M:%S')
            message = event['message'].strip()
            
            # Highlight errors
            if 'ERROR' in message or 'Error' in message or 'error' in message:
                print(f"   [{timestamp}] ✗ {message}")
                errors_found = True
            else:
                print(f"   [{timestamp}] {message}")
        
        return not errors_found
        
    except logs_client.exceptions.ResourceNotFoundException:
        print("\n   ✗ Log group not found")
        print("      Lambda has NEVER been invoked")
        return False
    except Exception as e:
        print(f"\n   ✗ Error: {e}")
        return False


def check_lambda_config():
    """Check Lambda configuration"""
    print("\n" + "=" * 60)
    print("4. CHECKING LAMBDA CONFIGURATION")
    print("=" * 60)
    
    lambda_client = boto3.client('lambda', region_name='us-east-1')
    function_name = 'ai-bharat-processor-dev-781694646599-us-east-1'
    
    try:
        response = lambda_client.get_function_configuration(
            FunctionName=function_name
        )
        
        print(f"\n   Runtime: {response['Runtime']}")
        print(f"   Timeout: {response['Timeout']}s")
        print(f"   Memory: {response['MemorySize']}MB")
        print(f"   Last Modified: {response['LastModified']}")
        
        # Check if function has required permissions
        policy_response = lambda_client.get_policy(FunctionName=function_name)
        policy = json.loads(policy_response['Policy'])
        
        has_sqs_permission = False
        for statement in policy['Statement']:
            if statement.get('Principal', {}).get('Service') == 'sqs.amazonaws.com':
                has_sqs_permission = True
                break
        
        if has_sqs_permission:
            print(f"   ✓ SQS has permission to invoke Lambda")
        else:
            print(f"   ✗ SQS does NOT have permission to invoke Lambda")
            return False
        
        return True
        
    except Exception as e:
        print(f"\n   ✗ Error: {e}")
        return False


def main():
    print("\n" + "=" * 60)
    print("AI BHARAT DEPLOYMENT DIAGNOSTICS")
    print("=" * 60)
    
    # Run all checks
    mapping_ok = check_event_source_mapping()
    queue_status = check_sqs_queue()
    logs_ok = check_lambda_logs()
    config_ok = check_lambda_config()
    
    # Summary
    print("\n" + "=" * 60)
    print("DIAGNOSIS SUMMARY")
    print("=" * 60)
    
    if not mapping_ok:
        print("\n✗ PROBLEM FOUND: Event source mapping is missing or disabled")
        print("\n   SOLUTION:")
        print("   1. Redeploy the stack:")
        print("      cd aws-infrastructure")
        print("      sam build")
        print("      sam deploy")
        print()
    elif queue_status == 'has_messages' and not logs_ok:
        print("\n✗ PROBLEM FOUND: Messages in queue but Lambda not processing")
        print("\n   SOLUTION:")
        print("   1. Check Lambda permissions")
        print("   2. Check event source mapping state")
        print("   3. Try disabling and re-enabling the event source mapping")
        print()
    elif queue_status == 'empty':
        print("\n✓ System appears healthy")
        print("\n   Queue is empty - ready for new jobs")
        print("\n   NEXT STEPS:")
        print("   1. Run: python test_api.py")
        print("   2. Monitor with: python check_processor_logs.py")
        print()
    elif logs_ok:
        print("\n✓ System appears healthy")
        print("\n   Lambda is processing messages successfully")
        print()
    else:
        print("\n⚠ Unable to determine root cause")
        print("\n   Check CloudWatch Logs manually:")
        print("   https://console.aws.amazon.com/cloudwatch/home?region=us-east-1#logsV2:log-groups/log-group/$252Faws$252Flambda$252Fai-bharat-processor-dev-781694646599-us-east-1")
        print()


if __name__ == "__main__":
    main()
