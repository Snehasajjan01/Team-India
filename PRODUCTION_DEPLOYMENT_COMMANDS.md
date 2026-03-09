# Production Deployment - Quick Reference

## Prerequisites Check

```bash
# Check SAM CLI
sam --version

# Check AWS CLI
aws --version

# Verify AWS credentials
aws sts get-caller-identity

# Check current region
aws configure get region
```

## Deployment Commands

### Option 1: Automated Script (Recommended)

```powershell
# Windows PowerShell
cd AI-for-Bharat
.\deploy-backend-production.ps1
```

### Option 2: Manual Deployment

```bash
# Navigate to infrastructure directory
cd AI-for-Bharat/aws-infrastructure

# Build the application
sam build

# Deploy to production
sam deploy --config-env prod

# Return to parent directory
cd ..
```

## Post-Deployment Verification

### Get Stack Outputs

```bash
# Get all stack outputs
aws cloudformation describe-stacks \
  --stack-name ai-bharat-stack-prod \
  --query "Stacks[0].Outputs" \
  --output table

# Get API endpoint only
aws cloudformation describe-stacks \
  --stack-name ai-bharat-stack-prod \
  --query "Stacks[0].Outputs[?OutputKey=='ApiEndpoint'].OutputValue" \
  --output text

# Get Frontend URL only
aws cloudformation describe-stacks \
  --stack-name ai-bharat-stack-prod \
  --query "Stacks[0].Outputs[?OutputKey=='FrontendUrl'].OutputValue" \
  --output text
```

### Verify Lambda Functions

```bash
# List all production Lambda functions
aws lambda list-functions \
  --query "Functions[?contains(FunctionName, 'ai-bharat-prod')].[FunctionName, Runtime, MemorySize, Timeout]" \
  --output table

# Get specific function details
aws lambda get-function \
  --function-name ai-bharat-processor-prod-{AccountId}-{Region}
```

### Check Lambda Logs

```bash
# Upload function logs
aws logs tail /aws/lambda/ai-bharat-upload-prod-{AccountId}-{Region} --follow

# Processor function logs
aws logs tail /aws/lambda/ai-bharat-processor-prod-{AccountId}-{Region} --follow

# Status function logs
aws logs tail /aws/lambda/ai-bharat-status-prod-{AccountId}-{Region} --follow
```

### Verify S3 Buckets

```bash
# List production buckets
aws s3 ls | grep ai-bharat-prod

# Check bucket contents
aws s3 ls s3://ai-bharat-input-prod-{AccountId}-{Region}/
aws s3 ls s3://ai-bharat-output-prod-{AccountId}-{Region}/
```

### Check DynamoDB Table

```bash
# Describe table
aws dynamodb describe-table \
  --table-name ai-bharat-jobs-prod \
  --query "Table.[TableName, TableStatus, ItemCount]" \
  --output table

# Scan table (first 10 items)
aws dynamodb scan \
  --table-name ai-bharat-jobs-prod \
  --max-items 10
```

### Verify SQS Queues

```bash
# List queues
aws sqs list-queues --queue-name-prefix ai-bharat-prod

# Get queue attributes
aws sqs get-queue-attributes \
  --queue-url https://sqs.us-east-1.amazonaws.com/{AccountId}/ai-bharat-processing-prod \
  --attribute-names All
```

## Testing Production API

### Quick Test (Single Language)

```bash
# Get API endpoint
API_ENDPOINT=$(aws cloudformation describe-stacks \
  --stack-name ai-bharat-stack-prod \
  --query "Stacks[0].Outputs[?OutputKey=='ApiEndpoint'].OutputValue" \
  --output text)

# Run quick test
python test-production-api.py --api-endpoint $API_ENDPOINT --quick
```

### Comprehensive Test (Multiple Languages)

```bash
# Test with English, Hindi, and Tamil
python test-production-api.py \
  --api-endpoint $API_ENDPOINT \
  --pdf test.pdf \
  --languages en,hi,ta
```

### Manual API Test

```bash
# Upload PDF
curl -X POST $API_ENDPOINT/upload \
  -F "file=@test.pdf" \
  -F "language=en"

# Check status (replace {job_id} with actual job ID)
curl $API_ENDPOINT/status/{job_id}
```

## Monitoring

### CloudWatch Metrics

```bash
# Get Lambda invocation count (last hour)
aws cloudwatch get-metric-statistics \
  --namespace AWS/Lambda \
  --metric-name Invocations \
  --dimensions Name=FunctionName,Value=ai-bharat-processor-prod-{AccountId}-{Region} \
  --start-time $(date -u -d '1 hour ago' +%Y-%m-%dT%H:%M:%S) \
  --end-time $(date -u +%Y-%m-%dT%H:%M:%S) \
  --period 3600 \
  --statistics Sum

# Get Lambda error count
aws cloudwatch get-metric-statistics \
  --namespace AWS/Lambda \
  --metric-name Errors \
  --dimensions Name=FunctionName,Value=ai-bharat-processor-prod-{AccountId}-{Region} \
  --start-time $(date -u -d '1 hour ago' +%Y-%m-%dT%H:%M:%S) \
  --end-time $(date -u +%Y-%m-%dT%H:%M:%S) \
  --period 3600 \
  --statistics Sum
```

### API Gateway Metrics

```bash
# Get API request count
aws cloudwatch get-metric-statistics \
  --namespace AWS/ApiGateway \
  --metric-name Count \
  --dimensions Name=ApiName,Value=ai-bharat-stack-prod \
  --start-time $(date -u -d '1 hour ago' +%Y-%m-%dT%H:%M:%S) \
  --end-time $(date -u +%Y-%m-%dT%H:%M:%S) \
  --period 3600 \
  --statistics Sum
```

## Troubleshooting

### Check Stack Status

```bash
# Get stack status
aws cloudformation describe-stacks \
  --stack-name ai-bharat-stack-prod \
  --query "Stacks[0].StackStatus" \
  --output text

# Get stack events (last 10)
aws cloudformation describe-stack-events \
  --stack-name ai-bharat-stack-prod \
  --max-items 10
```

### Check for Failed Resources

```bash
# List resources with issues
aws cloudformation describe-stack-resources \
  --stack-name ai-bharat-stack-prod \
  --query "StackResources[?ResourceStatus!='CREATE_COMPLETE' && ResourceStatus!='UPDATE_COMPLETE']"
```

### View Lambda Function Errors

```bash
# Get recent error logs
aws logs filter-log-events \
  --log-group-name /aws/lambda/ai-bharat-processor-prod-{AccountId}-{Region} \
  --filter-pattern "ERROR" \
  --max-items 10
```

## Rollback

### Cancel In-Progress Update

```bash
aws cloudformation cancel-update-stack \
  --stack-name ai-bharat-stack-prod
```

### Delete Stack (WARNING: Deletes all resources)

```bash
sam delete --stack-name ai-bharat-stack-prod
```

## Cost Monitoring

### Get Current Month Costs

```bash
# Get cost for AI Bharat resources
aws ce get-cost-and-usage \
  --time-period Start=$(date -u +%Y-%m-01),End=$(date -u +%Y-%m-%d) \
  --granularity MONTHLY \
  --metrics BlendedCost \
  --filter file://cost-filter.json
```

### Set Budget Alert

```bash
# Create budget for $50/month
aws budgets create-budget \
  --account-id {AccountId} \
  --budget file://budget.json \
  --notifications-with-subscribers file://budget-notifications.json
```

## Cleanup Commands

### Empty S3 Buckets (Before Deletion)

```bash
# Empty input bucket
aws s3 rm s3://ai-bharat-input-prod-{AccountId}-{Region}/ --recursive

# Empty output bucket
aws s3 rm s3://ai-bharat-output-prod-{AccountId}-{Region}/ --recursive

# Empty frontend bucket
aws s3 rm s3://ai-bharat-frontend-prod-{AccountId}/ --recursive
```

### Delete Stack

```bash
# Delete the entire stack
sam delete --stack-name ai-bharat-stack-prod --no-prompts
```

## Environment Variables for Frontend

After deployment, update frontend with production API endpoint:

```bash
# Get API endpoint
API_ENDPOINT=$(aws cloudformation describe-stacks \
  --stack-name ai-bharat-stack-prod \
  --query "Stacks[0].Outputs[?OutputKey=='ApiEndpoint'].OutputValue" \
  --output text)

# Update frontend .env file
echo "REACT_APP_API_ENDPOINT=$API_ENDPOINT" > ai-bharat-frontend/.env.production
```

## Quick Reference Table

| Command | Purpose |
|---------|---------|
| `sam build` | Build application |
| `sam deploy --config-env prod` | Deploy to production |
| `aws cloudformation describe-stacks` | Get stack info |
| `aws lambda list-functions` | List Lambda functions |
| `aws logs tail` | View Lambda logs |
| `aws s3 ls` | List S3 buckets |
| `aws dynamodb describe-table` | Check DynamoDB table |
| `python test-production-api.py` | Test API endpoints |
| `sam delete` | Delete stack |

## Support

For detailed information, see:
- `PRODUCTION_DEPLOYMENT_GUIDE.md` - Comprehensive deployment guide
- `aws-infrastructure/README.md` - Infrastructure documentation
- `IMPLEMENTATION_GUIDE.md` - Implementation details

## Notes

- Replace `{AccountId}` with your AWS account ID
- Replace `{Region}` with your AWS region (default: us-east-1)
- All commands assume you're in the `AI-for-Bharat` directory
- Ensure AWS credentials are configured before running commands
