# AI Bharat - Demo Guide for Evaluators

## 🎯 Quick Demo (5 minutes)

### Option 1: Live API Demo with Postman/cURL

**Step 1: Upload a PDF**
```bash
curl -X POST "https://wwyeliaold.execute-api.us-east-1.amazonaws.com/dev/upload" \
  -H "Content-Type: application/json" \
  -d '{
    "job_id": "demo-job-123",
    "language": "en",
    "pdf_s3_key": "input/demo.pdf"
  }'
```

**Step 2: Check Status**
```bash
curl "https://wwyeliaold.execute-api.us-east-1.amazonaws.com/dev/status/demo-job-123"
```

### Option 2: Run Test Script (Recommended)

```bash
python test_api.py
```

This will:
1. Upload the sample PDF (Scheme.pdf)
2. Show real-time processing status
3. Download all generated outputs
4. Display results in `outputs/` folder

**Expected Output:**
- ✅ JSON file with structured scheme data
- ✅ Text file with simplified explanation (120-150 words)
- ✅ MP3 audio file with narration
- ✅ Processing time: ~7 seconds

---

## 📊 AWS Console Walkthrough

### 1. CloudFormation Stack
**URL:** https://console.aws.amazon.com/cloudformation/home?region=us-east-1

**What to Show:**
- Stack Name: `ai-bharat-stack-dev`
- Status: `CREATE_COMPLETE`
- Resources Tab: Shows all 15+ AWS resources deployed
- Outputs Tab: API endpoints

**Screenshot Points:**
- Stack overview showing successful deployment
- Resources list (Lambda, S3, DynamoDB, API Gateway, SQS, SNS)

### 2. API Gateway
**URL:** https://console.aws.amazon.com/apigateway/home?region=us-east-1

**What to Show:**
- API Name: Look for your API
- Stage: `dev`
- Resources: `/upload` (GET, POST), `/status/{job_id}` (GET)
- CORS enabled for all endpoints

**Test in Console:**
1. Click on `/upload` → POST method
2. Click "Test" button
3. Show successful response

### 3. Lambda Functions
**URL:** https://console.aws.amazon.com/lambda/home?region=us-east-1

**Functions to Show:**

#### Upload Function
- Name: `ai-bharat-upload-dev-781694646599-us-east-1`
- Runtime: Python 3.11
- Memory: 512 MB
- Timeout: 30s
- **Show:** Recent invocations in Monitoring tab

#### Processor Function
- Name: `ai-bharat-processor-dev-781694646599-us-east-1`
- Runtime: Python 3.11
- Memory: 3000 MB (3 GB)
- Timeout: 890s (~15 min)
- **Show:** CloudWatch logs showing successful processing

#### Status Function
- Name: `ai-bharat-status-dev-781694646599-us-east-1`
- Runtime: Python 3.11
- Memory: 256 MB
- Timeout: 10s

### 4. S3 Buckets
**URL:** https://s3.console.aws.amazon.com/s3/home?region=us-east-1

**Buckets:**

#### Input Bucket
- Name: `ai-bharat-input-dev-781694646599-us-east-1`
- **Show:** Uploaded PDF files in `input/` folder

#### Output Bucket
- Name: `ai-bharat-output-dev-781694646599-us-east-1`
- **Show:** Generated outputs in `output/{job_id}/` folders:
  - `scheme.json` - Structured data
  - `explanation.txt` - Simplified text
  - `audio.mp3` - Audio narration

**Demo:** Download and play the audio file to show text-to-speech works

### 5. DynamoDB Table
**URL:** https://console.aws.amazon.com/dynamodbv2/home?region=us-east-1

**Table:** `ai-bharat-jobs-dev`

**What to Show:**
- Click "Explore table items"
- Show job records with:
  - `job_id`
  - `status`: "completed"
  - `language`: "en"
  - `processing_time_ms`: ~7000ms
  - `outputs`: S3 keys for generated files
  - `created_at`, `updated_at` timestamps

### 6. SQS Queue
**URL:** https://console.aws.amazon.com/sqs/home?region=us-east-1

**Queue:** `ai-bharat-processing-dev`

**What to Show:**
- Messages available: 0 (all processed)
- Messages in flight: 0
- **Explain:** This queue decouples upload from processing for scalability

### 7. CloudWatch Logs
**URL:** https://console.aws.amazon.com/cloudwatch/home?region=us-east-1#logsV2:log-groups

**Log Groups to Show:**

#### Processor Logs
- `/aws/lambda/ai-bharat-processor-dev-781694646599-us-east-1`
- **Show:** Recent log stream with:
  - "Processing job {job_id}"
  - "Extracted text from PDF"
  - "Simplified text"
  - "Generated audio"
  - "Job completed successfully"

---

## 🎬 Demo Script for Presentation

### Introduction (1 min)
"AI Bharat is a serverless application that makes government scheme information accessible to all Indian citizens, including those who are illiterate or have limited literacy."

### Architecture Overview (2 min)
**Show:** `aws-infrastructure/template.yaml` or draw architecture diagram

**Components:**
1. **API Gateway** - RESTful API endpoints
2. **Lambda Functions** - Serverless compute (Upload, Processor, Status)
3. **S3** - File storage (input PDFs, output files)
4. **DynamoDB** - Job tracking database
5. **SQS** - Asynchronous processing queue
6. **SNS** - Alerting and notifications

**Key Features:**
- Fully serverless (no servers to manage)
- Auto-scaling (handles 1 or 1000 requests)
- Pay-per-use pricing
- Multi-language support (English, Hindi, Kannada, Telugu, Tamil)

### Live Demo (3 min)

**Step 1: Upload PDF**
```bash
python test_api.py
```

**Narrate while running:**
- "Uploading a 5.7 MB government scheme PDF"
- "The API returns a job ID immediately"
- "Processing happens asynchronously in the background"

**Step 2: Show Processing**
- "Status changes from 'queued' to 'processing' to 'completed'"
- "Total processing time: ~7 seconds"

**Step 3: Show Outputs**
- Open `outputs/text.txt` - "Simplified from complex government language to 120-150 words"
- Play `outputs/audio.mp3` - "Audio narration for illiterate citizens"
- Open `outputs/json.json` - "Structured data for integration with other systems"

### AWS Console Walkthrough (4 min)

**Show in order:**
1. **CloudFormation** - "Entire infrastructure deployed as code"
2. **Lambda Functions** - "Serverless compute, only pay when code runs"
3. **S3 Buckets** - "Show generated files in output bucket"
4. **DynamoDB** - "Show job record with status 'completed'"
5. **CloudWatch Logs** - "Show processing logs proving it works"

---

## 📸 Screenshots to Capture

### Must-Have Screenshots:

1. **CloudFormation Stack - CREATE_COMPLETE**
   - Shows successful deployment
   - All resources created

2. **API Gateway - Endpoints**
   - Shows RESTful API structure
   - CORS configuration

3. **Lambda Functions - List**
   - All 3 functions deployed
   - Shows serverless architecture

4. **S3 Output Bucket - Generated Files**
   - Shows JSON, text, and audio files
   - Proves end-to-end processing works

5. **DynamoDB - Job Record**
   - Shows completed job with all metadata
   - Processing time, outputs, timestamps

6. **CloudWatch Logs - Successful Processing**
   - Shows log entries proving processing worked
   - No errors

7. **Test Script Output**
   - Terminal showing successful test run
   - "Test Completed Successfully! 🎉"

8. **Generated Outputs Folder**
   - Windows Explorer showing downloaded files
   - File sizes visible

---

## 🎤 Key Points to Emphasize

### Technical Excellence
✅ **Serverless Architecture** - No servers to manage, auto-scaling, cost-effective
✅ **Event-Driven** - Asynchronous processing with SQS
✅ **Infrastructure as Code** - Entire stack defined in SAM template
✅ **Multi-Language Support** - 5 Indian languages
✅ **RESTful API** - Standard HTTP endpoints
✅ **Monitoring & Logging** - CloudWatch integration

### Accessibility Features
✅ **Text Simplification** - Complex → Simple (120-150 words)
✅ **Audio Generation** - Text-to-speech for illiterate users
✅ **Multi-Language** - Supports regional languages
✅ **Structured Data** - JSON output for integration

### AWS Services Used
✅ **Lambda** - Serverless compute
✅ **API Gateway** - RESTful API
✅ **S3** - Object storage
✅ **DynamoDB** - NoSQL database
✅ **SQS** - Message queue
✅ **SNS** - Notifications
✅ **CloudWatch** - Monitoring & logging
✅ **IAM** - Security & permissions

---

## 🔗 Quick Links for Evaluators

### API Endpoints (Live)
- **Upload:** `https://wwyeliaold.execute-api.us-east-1.amazonaws.com/dev/upload`
- **Status:** `https://wwyeliaold.execute-api.us-east-1.amazonaws.com/dev/status/{job_id}`

### AWS Console (us-east-1)
- **CloudFormation:** https://console.aws.amazon.com/cloudformation/home?region=us-east-1
- **Lambda:** https://console.aws.amazon.com/lambda/home?region=us-east-1
- **S3:** https://s3.console.aws.amazon.com/s3/home?region=us-east-1
- **DynamoDB:** https://console.aws.amazon.com/dynamodbv2/home?region=us-east-1
- **API Gateway:** https://console.aws.amazon.com/apigateway/home?region=us-east-1
- **CloudWatch:** https://console.aws.amazon.com/cloudwatch/home?region=us-east-1

### Test Command
```bash
cd AI-for-Bharat
python test_api.py
```

---

## 📝 Evaluation Checklist

### Functionality ✅
- [ ] PDF upload works
- [ ] Text extraction successful
- [ ] Text simplification (120-150 words)
- [ ] Audio generation works
- [ ] Multi-language support
- [ ] Status API returns correct data
- [ ] Files stored in S3
- [ ] Job tracking in DynamoDB

### AWS Architecture ✅
- [ ] Serverless (Lambda-based)
- [ ] API Gateway configured
- [ ] S3 buckets created
- [ ] DynamoDB table created
- [ ] SQS queue configured
- [ ] CloudWatch logging enabled
- [ ] IAM roles properly configured

### Code Quality ✅
- [ ] Infrastructure as Code (SAM)
- [ ] Error handling implemented
- [ ] Logging throughout
- [ ] Modular code structure
- [ ] Requirements documented

---

## 🚀 Quick Test for Evaluators

If evaluators want to test themselves:

```bash
# Test with cURL
curl -X GET "https://wwyeliaold.execute-api.us-east-1.amazonaws.com/dev/upload?language=en&filename=test.pdf"

# You'll get a response with:
# - job_id
# - upload_url (presigned S3 URL)
# - pdf_s3_key

# Then check status:
curl "https://wwyeliaold.execute-api.us-east-1.amazonaws.com/dev/status/{job_id}"
```

---

## 📞 Support Information

**Stack Name:** `ai-bharat-stack-dev`
**Region:** `us-east-1` (US East - N. Virginia)
**Account ID:** `781694646599`

**Test Files Location:**
- Input PDF: `AI BHARATH(INDIA)/Scheme.pdf`
- Test Script: `test_api.py`
- Output Folder: `outputs/`

---

## ✨ Success Criteria Met

✅ **Deployed on AWS** - CloudFormation stack deployed successfully
✅ **Serverless Architecture** - All Lambda-based, no EC2 instances
✅ **Working API** - RESTful endpoints functional
✅ **End-to-End Processing** - PDF → Text → Audio pipeline works
✅ **Multi-Language** - Supports 5 Indian languages
✅ **Accessibility** - Text simplification + audio generation
✅ **Scalable** - Auto-scaling with SQS queue
✅ **Monitored** - CloudWatch logs and metrics
✅ **Tested** - Successful test run with real PDF

**Status: PRODUCTION READY** ✅
