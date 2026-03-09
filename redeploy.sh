#!/bin/bash

echo "============================================================"
echo "Redeploying AI Bharat Stack with API Gateway Fixes"
echo "============================================================"

cd aws-infrastructure

echo ""
echo "Building SAM application..."
sam build

if [ $? -ne 0 ]; then
    echo "✗ Build failed"
    exit 1
fi

echo ""
echo "Deploying to AWS..."
sam deploy --no-confirm-changeset

if [ $? -ne 0 ]; then
    echo "✗ Deployment failed"
    exit 1
fi

echo ""
echo "============================================================"
echo "Deployment Complete!"
echo "============================================================"
echo ""
echo "Fetching API endpoints..."
cd ..
python get_endpoints.py

echo ""
echo "Wait 30 seconds for API Gateway to stabilize, then test with:"
echo "python test_api.py"
