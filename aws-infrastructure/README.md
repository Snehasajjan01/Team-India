# AI Bharat AWS Infrastructure

This directory contains the AWS infrastructure configuration for the AI Bharat application using AWS SAM (Serverless Application Model).

## Prerequisites

- AWS CLI installed and configured
- AWS SAM CLI installed
- Python 3.11
- An AWS account with appropriate permissions

## Project Structure

```
aws-infrastructure/
├── template.yaml          # SAM template defining all AWS resources
├── samconfig.toml         # SAM configuration for different environments
└── README.md             # This file

lambda/
├── shared/               # Shared modules used by all Lambda functions
│   ├── config.py        # Configuration management
│   └── requirements.txt # Shared dependencies
├── upload/              # Upload Lambda function
│   ├── handler.py       # Lambda handler
│   └── requirements.txt # Function-specific dependencies
├── processor/           # Processor Lambda function
│   ├── handler.py       # Lambda handler
│   └── requirements.txt # Function-specific dependencies
└── status/              # Status Lambda function
    ├── handler.py       # Lambda handler
    └── requirements.txt # Function-specific dependencies
```

## Deployment

### 1. Build the application

```bash
cd aws-infrastructure
sam build
```

### 2. Deploy to development environment

```bash
sam deploy --config-env dev
```

### 3. Deploy to staging environment

```bash
sam deploy --config-env staging
```

### 4. Deploy to production environment

```bash
sam deploy --config-env prod
```

## Environment Variables

The following environment variables are automatically configured by SAM:

- `ENVIRONMENT`: Environment name (dev/staging/prod)
- `INPUT_BUCKET`: S3 bucket for PDF uploads
- `OUTPUT_BUCKET`: S3 bucket for generated outputs
- `JOBS_TABLE`: DynamoDB table for job tracking
- `QUEUE_URL`: SQS queue URL for async processing
- `SNS_TOPIC_ARN`: SNS topic for alerts (processor only)

## AWS Resources Created

### S3 Buckets
- **Input Bucket**: Stores uploaded PDFs (7-day retention)
- **Output Bucket**: Stores generated outputs (180-day retention with lifecycle transitions)

### DynamoDB Table
- **Jobs Table**: Tracks job status and metadata
  - Primary Key: `job_id`
  - GSI: `user_id-created_at-index`
  - GSI: `status-created_at-index`
  - TTL enabled on `ttl` attribute

### SQS Queues
- **Processing Queue**: Async job processing queue
- **Dead Letter Queue**: Failed message handling

### Lambda Functions
- **Upload Function**: Handles PDF uploads and job creation
- **Processor Function**: Processes PDFs and generates outputs
- **Status Function**: Returns job status and output links

### API Gateway
- **REST API**: Exposes endpoints for upload and status queries
  - `POST /upload`: Upload PDF and create job
  - `GET /status/{job_id}`: Get job status and outputs

### SNS Topic
- **Alert Topic**: Sends notifications for critical errors

## Monitoring

CloudWatch Logs are automatically created for all Lambda functions with the following log groups:

- `/aws/lambda/ai-bharat-upload-{env}`
- `/aws/lambda/ai-bharat-processor-{env}`
- `/aws/lambda/ai-bharat-status-{env}`

## Cost Estimation

For 10,000 jobs/month:
- Lambda: ~$21
- API Gateway: ~$0.10
- DynamoDB: ~$2
- S3: ~$2.30
- CloudWatch: ~$5
- Data Transfer: ~$4.50
- **Total**: ~$35/month

## Cleanup

To delete all resources:

```bash
sam delete --stack-name ai-bharat-stack-dev
```

## Troubleshooting

### Build fails
- Ensure Python 3.11 is installed
- Check that all requirements.txt files are present

### Deployment fails
- Verify AWS credentials are configured
- Check IAM permissions
- Ensure S3 bucket names are unique

### Lambda timeout
- Increase timeout in template.yaml
- Optimize processing code
- Consider using ECS for long-running tasks

## Support

For issues or questions, please refer to the main project documentation.
