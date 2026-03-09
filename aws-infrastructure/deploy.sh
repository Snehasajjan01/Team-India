#!/bin/bash

# AI Bharat AWS Deployment Script
# This script builds and deploys the entire AWS infrastructure

set -e  # Exit on error

echo "========================================="
echo "AI Bharat AWS Deployment Script"
echo "========================================="
echo ""

# Check prerequisites
echo "Checking prerequisites..."

if ! command -v aws &> /dev/null; then
    echo "ERROR: AWS CLI is not installed"
    echo "Please install AWS CLI: https://aws.amazon.com/cli/"
    exit 1
fi

if ! command -v sam &> /dev/null; then
    echo "ERROR: AWS SAM CLI is not installed"
    echo "Please install SAM CLI: https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/install-sam-cli.html"
    exit 1
fi

if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    exit 1
fi

echo "✓ All prerequisites installed"
echo ""

# Get environment
read -p "Enter environment (dev/staging/prod) [dev]: " ENV
ENV=${ENV:-dev}

if [[ ! "$ENV" =~ ^(dev|staging|prod)$ ]]; then
    echo "ERROR: Invalid environment. Must be dev, staging, or prod"
    exit 1
fi

echo "Deploying to environment: $ENV"
echo ""

# Build
echo "Building SAM application..."
sam build

if [ $? -ne 0 ]; then
    echo "ERROR: SAM build failed"
    exit 1
fi

echo "✓ Build completed"
echo ""

# Deploy
echo "Deploying to AWS..."
echo "This will create/update the following resources:"
echo "  - S3 Buckets (input and output)"
echo "  - DynamoDB Table (jobs)"
echo "  - SQS Queue (processing)"
echo "  - Lambda Functions (upload, processor, status)"
echo "  - API Gateway (REST API)"
echo "  - SNS Topic (alerts)"
echo ""

if [ "$ENV" == "prod" ]; then
    read -p "WARNING: Deploying to PRODUCTION. Continue? (yes/no): " CONFIRM
    if [ "$CONFIRM" != "yes" ]; then
        echo "Deployment cancelled"
        exit 0
    fi
fi

sam deploy --config-env $ENV

if [ $? -ne 0 ]; then
    echo "ERROR: SAM deploy failed"
    exit 1
fi

echo ""
echo "========================================="
echo "Deployment completed successfully!"
echo "========================================="
echo ""

# Get outputs
echo "Retrieving stack outputs..."
STACK_NAME="ai-bharat-stack-$ENV"

API_ENDPOINT=$(aws cloudformation describe-stacks \
    --stack-name $STACK_NAME \
    --query 'Stacks[0].Outputs[?OutputKey==`ApiEndpoint`].OutputValue' \
    --output text)

INPUT_BUCKET=$(aws cloudformation describe-stacks \
    --stack-name $STACK_NAME \
    --query 'Stacks[0].Outputs[?OutputKey==`InputBucketName`].OutputValue' \
    --output text)

OUTPUT_BUCKET=$(aws cloudformation describe-stacks \
    --stack-name $STACK_NAME \
    --query 'Stacks[0].Outputs[?OutputKey==`OutputBucketName`].OutputValue' \
    --output text)

echo ""
echo "Stack Outputs:"
echo "  API Endpoint: $API_ENDPOINT"
echo "  Input Bucket: $INPUT_BUCKET"
echo "  Output Bucket: $OUTPUT_BUCKET"
echo ""

echo "Next steps:"
echo "1. Test the API endpoints:"
echo "   POST $API_ENDPOINT/upload"
echo "   GET  $API_ENDPOINT/status/{job_id}"
echo ""
echo "2. Update your frontend with the API endpoint"
echo ""
echo "3. Monitor logs in CloudWatch:"
echo "   aws logs tail /aws/lambda/ai-bharat-upload-$ENV --follow"
echo "   aws logs tail /aws/lambda/ai-bharat-processor-$ENV --follow"
echo "   aws logs tail /aws/lambda/ai-bharat-status-$ENV --follow"
echo ""
echo "4. View the CloudWatch dashboard in AWS Console"
echo ""

# Save outputs to file
cat > deployment-outputs-$ENV.json <<EOF
{
  "environment": "$ENV",
  "api_endpoint": "$API_ENDPOINT",
  "input_bucket": "$INPUT_BUCKET",
  "output_bucket": "$OUTPUT_BUCKET",
  "deployed_at": "$(date -u +"%Y-%m-%dT%H:%M:%SZ")"
}
EOF

echo "Deployment outputs saved to: deployment-outputs-$ENV.json"
echo ""
echo "Deployment complete! 🎉"
