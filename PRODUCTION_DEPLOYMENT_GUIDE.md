# Production Deployment Guide - AI Bharat Backend

## Overview

This guide provides step-by-step instructions for deploying the AI Bharat backend to the production environment.

## Prerequisites

Before deploying to production, ensure you have:

1. **AWS SAM CLI** installed (version 1.70.0 or later)
   ```bash
   sam --version
   ```
   If not installed, follow: https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/install-sam-cli.html

2. **AWS CLI** configured with production credentials
   ```bash
   aws configure
   ```
   Ensure you have:
   - AWS Access Key ID
   - AWS Secret Access Key
   - Default region: `us-east-1`
   - Output format: `json`

3. **IAM Permissions** - Your AWS user/role must have permissions for:
   - CloudFormation (create/update stacks)
   - Lambda (create/update functions)
   - API Gateway (create/update APIs)
   - S3 (create/manage buckets)
   - DynamoDB (create/manage tables)
   - SQS (create/manage queues)
   - SNS (create/manage topics)
   - CloudFront (create/manage distributions)
   - IAM (create/manage roles and policies)

4. **Verify Current Configuration**
   ```bash
   aws sts get-caller-identity
   ```
   This shows which AWS account you're deploying to.

## Production Configuration

The production configuration is defined in `aws-infrastructure/samconfig.toml`:

```toml
[prod]
[prod.deploy]
[prod.deploy.parameters]
stack_name = "ai-bharat-stack-prod"
parameter_overrides = "Environment=prod"
confirm_changeset = true
```

### Key Production Settings

- **Stack Name**: `ai-bharat-stack-prod`
- **Environment**: `prod`
- **Region**: `us-east-1`
- **Changeset Confirmation**: Enabled (you'll review changes before applying)

### Resources Created

The production deployment will create:

1. **Lambda Functions**:
   - `ai-bharat-upload-prod-{AccountId}-{Region}` - Handles PDF uploads
   - `ai-bharat-processor-prod-{AccountId}-{Region}` - Processes PDFs (3GB memory, 890s timeout)
   - `ai-bharat-status-prod-{AccountId}-{Region}` - Returns job status

2. **S3 Buckets**:
   - `ai-bharat-input-prod-{AccountId}-{Region}` - Stores uploaded PDFs (7-day retention)
   - `ai-bharat-output-prod-{AccountId}-{Region}` - Stores generated outputs (180-day retention)
   - `ai-bharat-frontend-prod-{AccountId}` - Hosts frontend static files

3. **DynamoDB Table**:
   - `ai-bharat-jobs-prod` - Tracks job status and metadata

4. **SQS Queues**:
   - `ai-bharat-processing-prod` - Async job processing queue
   - `ai-bharat-dlq-prod` - Dead letter queue for failed messages

5. **API Gateway**:
   - REST API with endpoints:
     - `POST /prod/upload` - Upload PDF
     - `GET /prod/status/{job_id}` - Get job status

6. **CloudFront Distribution**:
   - CDN for frontend with HTTPS

7. **SNS Topic**:
   - `ai-bharat-alerts-prod` - Critical error notifications

8. **Lambda Layers**:
   - Fonts Layer - Noto Sans fonts for multilingual poster generation

## Deployment Methods

### Method 1: Automated Script (Recommended)

Use the provided PowerShell script for a guided deployment:

```powershell
cd AI-for-Bharat
.\deploy-backend-production.ps1
```

The script will:
1. Verify SAM CLI and AWS credentials
2. Show deployment confirmation prompt
3. Build the application
4. Deploy to production
5. Display stack outputs (API endpoints, bucket names, etc.)
6. Save outputs to `production-endpoints.json`

### Method 2: Manual Deployment

If you prefer manual control:

#### Step 1: Navigate to Infrastructure Directory
```bash
cd AI-for-Bharat/aws-infrastructure
```

#### Step 2: Build the Application
```bash
sam build
```

This compiles Lambda functions and prepares deployment artifacts.

#### Step 3: Deploy to Production
```bash
sam deploy --config-env prod
```

SAM will:
1. Package Lambda functions and layers
2. Upload artifacts to S3
3. Create CloudFormation changeset
4. Display changes for review
5. Ask for confirmation
6. Execute the changeset

#### Step 4: Confirm Deployment

When prompted, review the changeset carefully:
- Check resource changes (CREATE, UPDATE, DELETE)
- Verify IAM role changes
- Confirm deployment by typing `y`

#### Step 5: Wait for Completion

Deployment typically takes 5-10 minutes. SAM will show progress:
```
CloudFormation stack changeset
---------------------------------
Operation                LogicalResourceId        ResourceType
---------------------------------
+ Add                    UploadFunction           AWS::Lambda::Function
+ Add                    ProcessorFunction        AWS::Lambda::Function
...
```

## Post-Deployment Verification

### 1. Verify Lambda Functions

Check that all Lambda functions are deployed:

```bash
aws lambda list-functions --query "Functions[?contains(FunctionName, 'ai-bharat-prod')].[FunctionName, Runtime, MemorySize, Timeout]" --output table
```

Expected output:
```
-----------------------------------------------------------------
|                        ListFunctions                          |
+-----------------------------------------------+---------------+
|  ai-bharat-upload-prod-...                   |  python3.11   |
|  ai-bharat-processor-prod-...                |  python3.11   |
|  ai-bharat-status-prod-...                   |  python3.11   |
+-----------------------------------------------+---------------+
```

### 2. Get API Endpoints

Retrieve production API endpoints:

```bash
aws cloudformation describe-stacks --stack-name ai-bharat-stack-prod --query "Stacks[0].Outputs" --output table
```

Look for:
- `ApiEndpoint` - Upload endpoint
- `StatusApiEndpoint` - Status endpoint
- `FrontendUrl` - CloudFront URL

### 3. Test Upload Endpoint

Test the upload endpoint:

```bash
curl -X POST https://{api-id}.execute-api.us-east-1.amazonaws.com/prod/upload \
  -H "Content-Type: multipart/form-data" \
  -F "file=@test.pdf" \
  -F "language=en"
```

Expected response:
```json
{
  "job_id": "uuid-here",
  "status": "queued",
  "message": "Job created successfully"
}
```

### 4. Test Status Endpoint

Check job status:

```bash
curl https://{api-id}.execute-api.us-east-1.amazonaws.com/prod/status/{job_id}
```

Expected response:
```json
{
  "job_id": "uuid-here",
  "status": "completed",
  "outputs": {
    "scheme_json": "https://...",
    "explanation_txt": "https://...",
    "audio_mp3": "https://...",
    "poster_png": "https://...",
    "video_mp4": "https://..."
  }
}
```

### 5. Check Lambda Logs

View recent logs for each function:

```bash
# Upload function logs
aws logs tail /aws/lambda/ai-bharat-upload-prod-{AccountId}-{Region} --follow

# Processor function logs
aws logs tail /aws/lambda/ai-bharat-processor-prod-{AccountId}-{Region} --follow

# Status function logs
aws logs tail /aws/lambda/ai-bharat-status-prod-{AccountId}-{Region} --follow
```

### 6. Verify S3 Buckets

List production buckets:

```bash
aws s3 ls | grep ai-bharat-prod
```

Expected output:
```
ai-bharat-input-prod-{AccountId}-{Region}
ai-bharat-output-prod-{AccountId}-{Region}
ai-bharat-frontend-prod-{AccountId}
```

### 7. Check DynamoDB Table

Verify the jobs table exists:

```bash
aws dynamodb describe-table --table-name ai-bharat-jobs-prod --query "Table.[TableName, TableStatus, ItemCount]" --output table
```

### 8. Verify SQS Queues

List production queues:

```bash
aws sqs list-queues --queue-name-prefix ai-bharat-prod
```

## Integration Testing

Run the comprehensive test script:

```bash
cd AI-for-Bharat
python test_api.py --env prod
```

This will:
1. Upload test PDFs in multiple languages
2. Poll for job completion
3. Verify all output files are generated
4. Validate output file formats
5. Test audio and video playback

## Monitoring and Alerts

### CloudWatch Alarms

Set up alarms for production monitoring:

1. **Lambda Errors**:
   ```bash
   aws cloudwatch put-metric-alarm \
     --alarm-name ai-bharat-prod-lambda-errors \
     --alarm-description "Alert on Lambda errors" \
     --metric-name Errors \
     --namespace AWS/Lambda \
     --statistic Sum \
     --period 300 \
     --evaluation-periods 1 \
     --threshold 5 \
     --comparison-operator GreaterThanThreshold
   ```

2. **API Gateway 5xx Errors**:
   ```bash
   aws cloudwatch put-metric-alarm \
     --alarm-name ai-bharat-prod-api-errors \
     --alarm-description "Alert on API Gateway errors" \
     --metric-name 5XXError \
     --namespace AWS/ApiGateway \
     --statistic Sum \
     --period 300 \
     --evaluation-periods 1 \
     --threshold 10 \
     --comparison-operator GreaterThanThreshold
   ```

### CloudWatch Dashboards

Create a production dashboard:

```bash
aws cloudwatch put-dashboard --dashboard-name ai-bharat-prod \
  --dashboard-body file://cloudwatch-dashboard.json
```

## Rollback Procedure

If issues occur after deployment:

### Option 1: Rollback via CloudFormation

```bash
aws cloudformation cancel-update-stack --stack-name ai-bharat-stack-prod
```

### Option 2: Redeploy Previous Version

```bash
# Checkout previous version
git checkout <previous-commit>

# Rebuild and deploy
cd aws-infrastructure
sam build
sam deploy --config-env prod
```

### Option 3: Delete and Recreate

**WARNING**: This will delete all data!

```bash
sam delete --stack-name ai-bharat-stack-prod
```

Then redeploy from scratch.

## Troubleshooting

### Build Fails

**Error**: `Build failed`

**Solutions**:
1. Check Python version: `python --version` (should be 3.11)
2. Verify all `requirements.txt` files exist
3. Check for syntax errors in Lambda code
4. Ensure all dependencies are compatible

### Deployment Fails - Insufficient Permissions

**Error**: `User is not authorized to perform: cloudformation:CreateStack`

**Solution**: Ensure your IAM user/role has the required permissions listed in Prerequisites.

### Lambda Function Timeout

**Error**: `Task timed out after 890.00 seconds`

**Solutions**:
1. Check CloudWatch logs for the specific error
2. Verify input PDF is not too large (>10MB)
3. Check if external services (Polly, Translate) are responding
4. Consider increasing timeout in `template.yaml`

### API Gateway 403 Forbidden

**Error**: `{"message":"Forbidden"}`

**Solutions**:
1. Verify CORS configuration in `template.yaml`
2. Check API Gateway resource policies
3. Ensure Lambda function has correct permissions

### S3 Access Denied

**Error**: `Access Denied` when accessing output files

**Solutions**:
1. Check S3 bucket policies
2. Verify CloudFront OAC configuration
3. Ensure Lambda has S3 write permissions

### DynamoDB Throttling

**Error**: `ProvisionedThroughputExceededException`

**Solution**: The table uses PAY_PER_REQUEST billing, so this shouldn't occur. If it does, check for unusual traffic patterns.

## Cost Estimation

Production environment estimated monthly costs (based on 10,000 jobs/month):

| Service | Estimated Cost |
|---------|---------------|
| Lambda | $21.00 |
| API Gateway | $0.10 |
| DynamoDB | $2.00 |
| S3 Storage | $2.30 |
| S3 Requests | $0.50 |
| CloudWatch | $5.00 |
| Data Transfer | $4.50 |
| CloudFront | $1.00 |
| **Total** | **~$36.40/month** |

## Security Best Practices

1. **Enable CloudTrail** for audit logging
2. **Use AWS Secrets Manager** for sensitive configuration
3. **Enable S3 bucket versioning** for output bucket
4. **Set up AWS WAF** for API Gateway protection
5. **Enable VPC endpoints** for private AWS service access
6. **Implement API throttling** to prevent abuse
7. **Use AWS KMS** for encryption at rest
8. **Enable MFA** for AWS console access

## Maintenance

### Regular Tasks

1. **Monitor CloudWatch Logs** daily
2. **Review CloudWatch Alarms** weekly
3. **Check S3 storage costs** monthly
4. **Update Lambda runtimes** when new versions available
5. **Review and rotate IAM credentials** quarterly

### Backup Strategy

1. **DynamoDB**: Enable point-in-time recovery
   ```bash
   aws dynamodb update-continuous-backups \
     --table-name ai-bharat-jobs-prod \
     --point-in-time-recovery-specification PointInTimeRecoveryEnabled=true
   ```

2. **S3**: Enable versioning on output bucket
   ```bash
   aws s3api put-bucket-versioning \
     --bucket ai-bharat-output-prod-{AccountId}-{Region} \
     --versioning-configuration Status=Enabled
   ```

## Support and Documentation

- **AWS SAM Documentation**: https://docs.aws.amazon.com/serverless-application-model/
- **AWS Lambda Documentation**: https://docs.aws.amazon.com/lambda/
- **Project README**: `AI-for-Bharat/README.md`
- **Implementation Guide**: `AI-for-Bharat/IMPLEMENTATION_GUIDE.md`

## Conclusion

After successful deployment:

1. ✅ All Lambda functions are deployed and running
2. ✅ API endpoints are accessible
3. ✅ S3 buckets are created and configured
4. ✅ DynamoDB table is ready
5. ✅ CloudFront distribution is active
6. ✅ Monitoring and alerts are configured

**Next Steps**:
- Deploy frontend to production (Task 17.2)
- Run comprehensive integration tests
- Update documentation with production URLs
- Notify stakeholders of production deployment
