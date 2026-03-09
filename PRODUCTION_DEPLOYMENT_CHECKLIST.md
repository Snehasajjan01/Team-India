# Production Deployment Checklist - Task 17.1

## Pre-Deployment Checklist

### Prerequisites
- [ ] AWS SAM CLI installed and accessible (`sam --version`)
- [ ] AWS CLI configured with production credentials (`aws configure`)
- [ ] Verified AWS account and region (`aws sts get-caller-identity`)
- [ ] IAM permissions verified (CloudFormation, Lambda, API Gateway, S3, DynamoDB, SQS, SNS, CloudFront)
- [ ] Reviewed SAM configuration in `aws-infrastructure/samconfig.toml`
- [ ] Reviewed SAM template in `aws-infrastructure/template.yaml`

### Code Readiness
- [x] All Lambda functions implemented and tested
- [x] Language configuration complete (17 languages)
- [x] AWS Polly integration implemented
- [x] AWS Translate integration implemented
- [x] Enhanced poster generator implemented
- [x] Enhanced video generator implemented
- [x] Fonts Lambda Layer prepared
- [x] All dependencies listed in requirements.txt files

### Configuration Review
- [ ] Production environment variables reviewed
- [ ] Stack name confirmed: `ai-bharat-stack-prod`
- [ ] Region confirmed: `us-east-1`
- [ ] Resource naming conventions verified
- [ ] Lifecycle policies reviewed (S3 retention, DynamoDB TTL)
- [ ] CORS configuration reviewed
- [ ] IAM policies reviewed (least privilege)

## Deployment Steps

### Step 1: Build Application
- [ ] Navigate to `AI-for-Bharat/aws-infrastructure` directory
- [ ] Run `sam build`
- [ ] Build completed successfully
- [ ] No build errors or warnings

### Step 2: Deploy to Production
- [ ] Run `sam deploy --config-env prod`
- [ ] Review changeset displayed by SAM
- [ ] Verify resources to be created/updated:
  - [ ] Lambda Functions (Upload, Processor, Status)
  - [ ] API Gateway
  - [ ] S3 Buckets (Input, Output, Frontend)
  - [ ] DynamoDB Table
  - [ ] SQS Queues (Processing, DLQ)
  - [ ] SNS Topic
  - [ ] CloudFront Distribution
  - [ ] Lambda Layers (Fonts)
  - [ ] IAM Roles and Policies
- [ ] Confirm deployment (type 'y')
- [ ] Wait for deployment to complete (5-10 minutes)
- [ ] Deployment completed successfully
- [ ] No deployment errors

### Step 3: Retrieve Stack Outputs
- [ ] Run: `aws cloudformation describe-stacks --stack-name ai-bharat-stack-prod --query "Stacks[0].Outputs"`
- [ ] Record API endpoint URL
- [ ] Record Status API endpoint URL
- [ ] Record Frontend URL (CloudFront)
- [ ] Record S3 bucket names
- [ ] Record DynamoDB table name
- [ ] Record SQS queue URL
- [ ] Save outputs to `production-endpoints.json`

## Post-Deployment Verification

### Lambda Functions Verification
- [ ] Upload function deployed: `ai-bharat-upload-prod-{AccountId}-{Region}`
- [ ] Processor function deployed: `ai-bharat-processor-prod-{AccountId}-{Region}`
- [ ] Status function deployed: `ai-bharat-status-prod-{AccountId}-{Region}`
- [ ] All functions have correct runtime (python3.11)
- [ ] Processor function has 3000 MB memory
- [ ] Processor function has 890s timeout
- [ ] Fonts Layer attached to Processor function
- [ ] Environment variables configured correctly

### API Gateway Verification
- [ ] API Gateway created successfully
- [ ] Upload endpoint accessible: `POST /prod/upload`
- [ ] Status endpoint accessible: `GET /prod/status/{job_id}`
- [ ] CORS configured correctly
- [ ] API responds to OPTIONS requests

### S3 Buckets Verification
- [ ] Input bucket created: `ai-bharat-input-prod-{AccountId}-{Region}`
- [ ] Output bucket created: `ai-bharat-output-prod-{AccountId}-{Region}`
- [ ] Frontend bucket created: `ai-bharat-frontend-prod-{AccountId}`
- [ ] Bucket encryption enabled
- [ ] Lifecycle policies configured
- [ ] CORS configured on output bucket
- [ ] Public access blocked appropriately

### DynamoDB Verification
- [ ] Jobs table created: `ai-bharat-jobs-prod`
- [ ] Table status: ACTIVE
- [ ] Primary key configured: `job_id`
- [ ] GSI created: `user_id-created_at-index`
- [ ] GSI created: `status-created_at-index`
- [ ] TTL enabled on `ttl` attribute
- [ ] Billing mode: PAY_PER_REQUEST

### SQS Verification
- [ ] Processing queue created: `ai-bharat-processing-prod`
- [ ] Dead letter queue created: `ai-bharat-dlq-prod`
- [ ] Visibility timeout: 900 seconds
- [ ] Message retention: 86400 seconds (24 hours)
- [ ] Redrive policy configured (max 3 retries)

### CloudFront Verification
- [ ] Distribution created successfully
- [ ] Distribution status: Deployed
- [ ] HTTPS enabled
- [ ] Origin Access Control configured
- [ ] Custom error responses configured (403, 404 → index.html)
- [ ] Caching configured appropriately

### IAM Verification
- [ ] Lambda execution roles created
- [ ] Polly permissions granted to Processor function
- [ ] Translate permissions granted to Processor function
- [ ] S3 permissions configured correctly
- [ ] DynamoDB permissions configured correctly
- [ ] SQS permissions configured correctly
- [ ] SNS permissions configured correctly

## Functional Testing

### API Endpoint Testing
- [ ] Test upload endpoint with sample PDF (English)
  - [ ] Upload successful
  - [ ] Job ID returned
  - [ ] Status: queued
- [ ] Test status endpoint with job ID
  - [ ] Status check successful
  - [ ] Job progresses: queued → processing → completed
  - [ ] Processing completes within expected time (<15 seconds)

### Output Verification
- [ ] All 5 output files generated:
  - [ ] scheme.json (valid JSON)
  - [ ] explanation.txt (UTF-8 text)
  - [ ] audio.mp3 (valid MP3 file)
  - [ ] poster.png (valid PNG, 1080x1920)
  - [ ] video.mp4 (valid MP4 with audio)
- [ ] Output files accessible via S3 URLs
- [ ] Output files have correct content-type headers

### Multi-Language Testing
- [ ] Test with English (en)
- [ ] Test with Hindi (hi)
- [ ] Test with Tamil (ta)
- [ ] Verify outputs are in correct language
- [ ] Verify Unicode rendering in posters
- [ ] Verify audio uses correct Polly voice

### Error Handling Testing
- [ ] Test with invalid file type (should reject)
- [ ] Test with oversized file (should reject)
- [ ] Test with invalid language code (should handle gracefully)
- [ ] Test with corrupted PDF (should fail gracefully)
- [ ] Verify error messages are user-friendly

## Monitoring Setup

### CloudWatch Logs
- [ ] Log groups created for all Lambda functions
- [ ] Logs are being written correctly
- [ ] No unexpected errors in logs
- [ ] Log retention configured (default: never expire)

### CloudWatch Metrics
- [ ] Lambda invocation metrics visible
- [ ] Lambda error metrics visible
- [ ] Lambda duration metrics visible
- [ ] API Gateway request metrics visible
- [ ] API Gateway error metrics visible

### CloudWatch Alarms (Optional)
- [ ] Lambda error alarm created
- [ ] API Gateway 5xx error alarm created
- [ ] DynamoDB throttling alarm created
- [ ] SQS dead letter queue alarm created

### SNS Notifications (Optional)
- [ ] SNS topic subscribed to email/SMS
- [ ] Test notification sent successfully

## Performance Testing

### Load Testing
- [ ] Test with 10 concurrent uploads
- [ ] Test with 50 concurrent uploads
- [ ] Verify no throttling errors
- [ ] Verify processing times remain acceptable
- [ ] Verify no Lambda timeouts

### Stress Testing
- [ ] Test with maximum file size (10 MB)
- [ ] Test with long documents (>10 pages)
- [ ] Test with complex PDFs (images, tables)
- [ ] Verify memory usage stays within limits
- [ ] Verify no out-of-memory errors

## Security Verification

### Access Control
- [ ] S3 buckets have appropriate access controls
- [ ] API Gateway has no public write access
- [ ] Lambda functions have least privilege IAM roles
- [ ] DynamoDB table has encryption at rest
- [ ] CloudFront uses HTTPS only

### Data Protection
- [ ] Input PDFs are encrypted in S3
- [ ] Output files are encrypted in S3
- [ ] DynamoDB data is encrypted
- [ ] SQS messages are encrypted in transit
- [ ] No sensitive data in CloudWatch logs

## Documentation Updates

- [ ] Update README with production URLs
- [ ] Document production API endpoints
- [ ] Update deployment documentation
- [ ] Create runbook for common operations
- [ ] Document monitoring and alerting setup
- [ ] Update architecture diagrams with production details

## Stakeholder Communication

- [ ] Notify team of successful deployment
- [ ] Share production API endpoints
- [ ] Share CloudFront URL for frontend
- [ ] Provide access to CloudWatch dashboards
- [ ] Schedule post-deployment review meeting

## Rollback Plan

- [ ] Document current deployment version/commit
- [ ] Test rollback procedure in staging
- [ ] Prepare rollback commands
- [ ] Identify rollback decision criteria
- [ ] Assign rollback authority

## Cost Monitoring

- [ ] Review estimated monthly costs
- [ ] Set up cost alerts (optional)
- [ ] Configure budget notifications (optional)
- [ ] Monitor actual costs after 24 hours
- [ ] Monitor actual costs after 7 days

## Compliance and Governance

- [ ] Deployment approved by appropriate authority
- [ ] Change management ticket created/updated
- [ ] Deployment documented in change log
- [ ] Compliance requirements met
- [ ] Audit trail maintained

## Final Sign-Off

### Deployment Completed By
- Name: ___________________________
- Date: ___________________________
- Time: ___________________________

### Verification Completed By
- Name: ___________________________
- Date: ___________________________
- Time: ___________________________

### Production Approval
- Name: ___________________________
- Role: ___________________________
- Date: ___________________________
- Signature: ___________________________

## Notes and Issues

### Issues Encountered
```
[Document any issues encountered during deployment]
```

### Resolutions Applied
```
[Document how issues were resolved]
```

### Outstanding Items
```
[List any items that need follow-up]
```

### Lessons Learned
```
[Document lessons learned for future deployments]
```

## Next Steps

After completing this checklist:

1. ✅ Task 17.1 Complete: Backend deployed to production
2. ⏭️ Task 17.2: Deploy frontend to production
3. ⏭️ Task 17.3: Configure monitoring and alerts
4. ⏭️ Task 17.4: Update documentation

---

**Deployment Status**: ⬜ Not Started | 🟡 In Progress | ✅ Complete | ❌ Failed

**Overall Status**: _________________

**Completion Date**: _________________
