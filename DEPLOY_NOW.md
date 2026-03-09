# Deploy Backend to Production - Execute Now

## Quick Start - Run These Commands

### Step 1: Open PowerShell/Terminal

Open PowerShell (Windows) or Terminal (Mac/Linux) and navigate to the AI-for-Bharat directory.

### Step 2: Run Deployment Script

**Windows PowerShell:**
```powershell
cd AI-for-Bharat
.\deploy-backend-production.ps1
```

**Mac/Linux:**
```bash
cd AI-for-Bharat
chmod +x deploy-backend-production.ps1
./deploy-backend-production.ps1
```

The script will:
1. ✅ Check SAM CLI installation
2. ✅ Verify AWS credentials
3. ✅ Show deployment confirmation
4. ✅ Build the application
5. ✅ Deploy to production
6. ✅ Display stack outputs
7. ✅ Save endpoints to file

### Alternative: Manual Deployment

If you prefer manual control:

```bash
# Navigate to infrastructure directory
cd AI-for-Bharat/aws-infrastructure

# Build
sam build

# Deploy
sam deploy --config-env prod

# Get outputs
aws cloudformation describe-stacks --stack-name ai-bharat-stack-prod --query "Stacks[0].Outputs" --output table
```

## What to Expect

### During Deployment

1. **Build Phase** (1-2 minutes)
   - SAM compiles Lambda functions
   - Packages dependencies
   - Prepares deployment artifacts

2. **Changeset Review** (30 seconds)
   - SAM shows resources to be created/updated
   - You'll be asked to confirm (type 'y')

3. **Deployment Phase** (5-10 minutes)
   - CloudFormation creates/updates resources
   - Progress shown in real-time
   - Resources created:
     - 3 Lambda Functions
     - 1 API Gateway
     - 3 S3 Buckets
     - 1 DynamoDB Table
     - 2 SQS Queues
     - 1 SNS Topic
     - 1 CloudFront Distribution
     - 1 Lambda Layer

4. **Completion**
   - Stack outputs displayed
   - API endpoints shown
   - Deployment successful message

### Expected Output

```
CloudFormation stack changeset
---------------------------------
Operation                LogicalResourceId        ResourceType
---------------------------------
+ Add                    UploadFunction           AWS::Lambda::Function
+ Add                    ProcessorFunction        AWS::Lambda::Function
+ Add                    StatusFunction           AWS::Lambda::Function
+ Add                    AIBharatApi              AWS::Serverless::Api
+ Add                    InputBucket              AWS::S3::Bucket
+ Add                    OutputBucket             AWS::S3::Bucket
+ Add                    FrontendBucket           AWS::S3::Bucket
+ Add                    JobsTable                AWS::DynamoDB::Table
+ Add                    ProcessingQueue          AWS::SQS::Queue
+ Add                    DeadLetterQueue          AWS::SQS::Queue
+ Add                    AlertTopic               AWS::SNS::Topic
+ Add                    FrontendDistribution     AWS::CloudFront::Distribution
+ Add                    FontsLayer               AWS::Lambda::LayerVersion
---------------------------------

Changeset created successfully. Run the following command to review changes:
sam deploy --config-env prod

Deploy this changeset? [y/N]: y

Deploying with following values
===============================
Stack name                   : ai-bharat-stack-prod
Region                       : us-east-1
Confirm changeset            : True
Deployment s3 bucket         : aws-sam-cli-managed-default-samclisourcebucket-...
Capabilities                 : ["CAPABILITY_IAM"]
Parameter overrides          : {"Environment": "prod"}

Initiating deployment
=====================

Waiting for changeset to be created..

CloudFormation stack changeset
---------------------------------
Operation                LogicalResourceId        ResourceType
---------------------------------
...

2024-XX-XX XX:XX:XX - Waiting for stack create/update to complete

CloudFormation events from stack operations
---------------------------------
ResourceStatus           ResourceType             LogicalResourceId
---------------------------------
CREATE_IN_PROGRESS       AWS::CloudFormation::Stack   ai-bharat-stack-prod
CREATE_IN_PROGRESS       AWS::S3::Bucket          InputBucket
CREATE_IN_PROGRESS       AWS::S3::Bucket          OutputBucket
...
CREATE_COMPLETE          AWS::Lambda::Function    UploadFunction
CREATE_COMPLETE          AWS::Lambda::Function    ProcessorFunction
CREATE_COMPLETE          AWS::Lambda::Function    StatusFunction
CREATE_COMPLETE          AWS::CloudFormation::Stack   ai-bharat-stack-prod
---------------------------------

Successfully created/updated stack - ai-bharat-stack-prod in us-east-1

Stack Outputs:
---------------------------------
OutputKey                OutputValue
---------------------------------
ApiEndpoint              https://xxxxxxxxxx.execute-api.us-east-1.amazonaws.com/prod/upload
StatusApiEndpoint        https://xxxxxxxxxx.execute-api.us-east-1.amazonaws.com/prod/status/{job_id}
FrontendUrl              https://xxxxxxxxxxxxxx.cloudfront.net
InputBucketName          ai-bharat-input-prod-123456789012-us-east-1
OutputBucketName         ai-bharat-output-prod-123456789012-us-east-1
FrontendBucketName       ai-bharat-frontend-prod-123456789012
JobsTableName            ai-bharat-jobs-prod
QueueUrl                 https://sqs.us-east-1.amazonaws.com/123456789012/ai-bharat-processing-prod
---------------------------------
```

## After Deployment

### 1. Save the API Endpoint

Copy the `ApiEndpoint` value from the output. You'll need it for testing and frontend configuration.

Example:
```
https://abc123xyz.execute-api.us-east-1.amazonaws.com/prod
```

### 2. Test the API

Run the test script:

```bash
# Quick test (English only)
python test-production-api.py --api-endpoint "YOUR_API_ENDPOINT" --quick

# Comprehensive test (multiple languages)
python test-production-api.py --api-endpoint "YOUR_API_ENDPOINT" --pdf test.pdf --languages en,hi,ta
```

### 3. Verify Lambda Functions

```bash
aws lambda list-functions --query "Functions[?contains(FunctionName, 'ai-bharat-prod')].[FunctionName, Runtime, MemorySize]" --output table
```

### 4. Check Logs

```bash
# Get your account ID and region
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
REGION=$(aws configure get region)

# View processor logs
aws logs tail /aws/lambda/ai-bharat-processor-prod-${ACCOUNT_ID}-${REGION} --follow
```

## Troubleshooting

### Issue: SAM CLI not found

**Solution:**
```bash
# Install SAM CLI
# Windows (using Chocolatey)
choco install aws-sam-cli

# Mac (using Homebrew)
brew install aws-sam-cli

# Linux
pip install aws-sam-cli
```

### Issue: AWS credentials not configured

**Solution:**
```bash
aws configure
# Enter your AWS Access Key ID
# Enter your AWS Secret Access Key
# Enter region: us-east-1
# Enter output format: json
```

### Issue: Insufficient permissions

**Error:** `User is not authorized to perform: cloudformation:CreateStack`

**Solution:** Ensure your IAM user/role has the following policies:
- CloudFormationFullAccess
- AWSLambdaFullAccess
- AmazonAPIGatewayAdministrator
- AmazonS3FullAccess
- AmazonDynamoDBFullAccess
- AmazonSQSFullAccess
- AmazonSNSFullAccess
- CloudFrontFullAccess
- IAMFullAccess (or specific permissions for role creation)

### Issue: Build fails

**Error:** `Build failed`

**Solution:**
1. Check Python version: `python --version` (should be 3.11)
2. Verify all requirements.txt files exist
3. Check for syntax errors in Lambda code
4. Try cleaning and rebuilding:
   ```bash
   cd aws-infrastructure
   rm -rf .aws-sam
   sam build
   ```

### Issue: Deployment fails

**Error:** `Stack creation failed`

**Solution:**
1. Check CloudFormation events:
   ```bash
   aws cloudformation describe-stack-events --stack-name ai-bharat-stack-prod --max-items 20
   ```
2. Look for specific resource failures
3. Fix the issue and redeploy

### Issue: Lambda timeout during testing

**Error:** `Task timed out after 890.00 seconds`

**Solution:**
1. Check CloudWatch logs for specific error
2. Verify PDF is not too large (>10MB)
3. Check if AWS Polly/Translate are responding
4. Verify fonts layer is attached correctly

## Verification Checklist

After deployment, verify:

- [ ] All 3 Lambda functions deployed
- [ ] API Gateway endpoints accessible
- [ ] S3 buckets created
- [ ] DynamoDB table created
- [ ] SQS queues created
- [ ] CloudFront distribution deployed
- [ ] Test upload successful
- [ ] Test status check successful
- [ ] All 5 output files generated
- [ ] Outputs accessible via URLs

## Next Steps

Once deployment is successful:

1. ✅ **Task 17.1 Complete** - Backend deployed to production
2. ⏭️ **Task 17.2** - Deploy frontend to production
3. ⏭️ **Task 17.3** - Configure monitoring and alerts
4. ⏭️ **Task 17.4** - Update documentation

## Support Files Created

I've created the following files to help you:

1. **deploy-backend-production.ps1** - Automated deployment script
2. **PRODUCTION_DEPLOYMENT_GUIDE.md** - Comprehensive deployment guide
3. **PRODUCTION_DEPLOYMENT_COMMANDS.md** - Quick command reference
4. **PRODUCTION_DEPLOYMENT_CHECKLIST.md** - Detailed checklist
5. **test-production-api.py** - Production API testing script
6. **DEPLOY_NOW.md** - This file (quick start guide)

## Questions?

If you encounter any issues:

1. Check the troubleshooting section above
2. Review CloudWatch logs
3. Check CloudFormation events
4. Refer to PRODUCTION_DEPLOYMENT_GUIDE.md for detailed information

## Ready to Deploy?

Run this command now:

```powershell
cd AI-for-Bharat
.\deploy-backend-production.ps1
```

Good luck! 🚀
