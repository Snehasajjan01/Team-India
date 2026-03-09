# AI Bharat AWS Implementation Guide

## Progress Summary

### Completed Tasks

1. ✅ **Task 1**: Set up AWS infrastructure and project structure
   - Created SAM template with all AWS resources
   - Set up directory structure for Lambda functions
   - Created configuration management
   - Created requirements.txt files

2. ✅ **Task 2.1-2.2**: Implemented data models and DynamoDB integration
   - Created Job model with all attributes
   - Implemented JobRepository with CRUD operations
   - Added query methods for GSIs

3. ✅ **Task 3.1-3.2**: Set up S3 buckets and storage operations
   - S3 bucket configurations in SAM template
   - Implemented S3Operations class with retry logic
   - Added pre-signed URL generation

4. ✅ **Task 4.1**: Implemented Upload Lambda function
   - PDF validation (type, size, magic bytes)
   - Job creation and SQS queuing
   - Comprehensive error handling

5. ✅ **Task 6.1**: Adapted text extraction module for Lambda
   - Enhanced error handling
   - Added S3 integration
   - Improved garbled text detection

6. ✅ **Task 7.1**: Adapted simplifier for multi-language support
   - Jargon removal logic
   - Word count constraints (120-150 words)
   - Sentence length validation

## Files Created

```
AI-for-Bharat/
├── aws-infrastructure/
│   ├── template.yaml              # SAM template with all AWS resources
│   ├── samconfig.toml             # SAM configuration
│   └── README.md                  # Infrastructure documentation
├── lambda/
│   ├── shared/
│   │   ├── config.py              # Configuration management
│   │   ├── models.py              # Job data model and repository
│   │   ├── s3_operations.py      # S3 operations with retry logic
│   │   ├── text_extractor.py     # PDF text extraction
│   │   ├── simplifier.py          # Text simplification
│   │   └── requirements.txt       # Shared dependencies
│   ├── upload/
│   │   ├── handler.py             # Upload Lambda handler
│   │   └── requirements.txt       # Upload dependencies
│   ├── processor/
│   │   └── requirements.txt       # Processor dependencies
│   └── status/
│       └── requirements.txt       # Status dependencies
└── IMPLEMENTATION_GUIDE.md        # This file
```

## Remaining Tasks

### High Priority (Core Functionality)

1. **Task 8**: Refactor translation and audio modules
   - Copy translator.py and voice.py to lambda/shared/
   - Add retry logic for external services
   - Optimize for Lambda environment

2. **Task 9**: Implement poster generation module
   - Create PosterGenerator class using Pillow
   - Support all 5 languages with Noto fonts
   - Implement layout sections (title, eligibility, benefits, etc.)

3. **Task 11**: Implement video generation module
   - Create VideoGenerator class using MoviePy
   - Synchronize text with audio narration
   - Generate MP4 output (1-2 minutes)

4. **Task 12**: Implement main Processor Lambda function
   - Integrate all processing modules
   - Execute full pipeline (extract → simplify → translate → audio → poster → video)
   - Upload outputs to S3
   - Update job status

5. **Task 14**: Implement Status Lambda function
   - Query DynamoDB for job status
   - Generate pre-signed URLs for outputs
   - Return job status and links

6. **Task 21**: Update Streamlit frontend for async workflow
   - Replace synchronous processing with API calls
   - Add polling mechanism
   - Display poster and video outputs

### Medium Priority (Infrastructure)

7. **Task 15**: Set up SQS queue (already in SAM template, just deploy)

8. **Task 16**: Implement API Gateway endpoints (already in SAM template)

9. **Task 19**: Implement monitoring and alerting
   - CloudWatch logging
   - CloudWatch dashboard
   - SNS alerts

10. **Task 25**: Create deployment scripts
    - SAM deployment script
    - Lambda packaging script
    - Deployment documentation

### Low Priority (Optional)

11. **Property-based tests** (marked with * in tasks.md)
12. **Task 17**: Authentication and security
13. **Task 20**: Caching and optimization
14. **Task 22-23**: Amplify and CloudFront setup
15. **Task 24**: Lifecycle policies
16. **Task 26**: Integration testing

## Next Steps

### Step 1: Complete Core Processing Modules

Copy and adapt the existing modules:

```bash
# Copy translator and voice modules
cp "AI-for-Bharat/AI BHARATH(INDIA)/translator.py" AI-for-Bharat/lambda/shared/
cp "AI-for-Bharat/AI BHARATH(INDIA)/voice.py" AI-for-Bharat/lambda/shared/
```

Then adapt them for Lambda environment with proper error handling.

### Step 2: Implement Poster Generation

Create `AI-for-Bharat/lambda/shared/poster_generator.py`:

```python
from PIL import Image, ImageDraw, ImageFont
from typing import Dict

class PosterGenerator:
    def __init__(self, width: int = 1080, height: int = 1920):
        self.width = width
        self.height = height
        
    def generate(self, schema: Dict, language: str) -> bytes:
        # Create poster image
        # Add title, sections, icons
        # Return PNG bytes
        pass
```

Key requirements:
- Support all 5 languages (en, hi, kn, te, ta)
- Use Noto fonts for Indian scripts
- Include all scheme information
- Generate PNG output

### Step 3: Implement Video Generation

Create `AI-for-Bharat/lambda/shared/video_generator.py`:

```python
from moviepy.editor import VideoClip, TextClip, AudioFileClip
from typing import Dict

class VideoGenerator:
    def __init__(self, width: int = 1280, height: int = 720):
        self.width = width
        self.height = height
        
    def generate(self, schema: Dict, audio_bytes: bytes, language: str) -> bytes:
        # Create video with text and audio
        # Synchronize text display with narration
        # Return MP4 bytes
        pass
```

Key requirements:
- Duration: 60-120 seconds
- Resolution: 1280x720 (720p)
- Format: MP4 with H.264 codec
- Synchronized audio and text

### Step 4: Implement Processor Lambda

Create `AI-for-Bharat/lambda/processor/handler.py`:

```python
def lambda_handler(event, context):
    # 1. Parse SQS message
    # 2. Download PDF from S3
    # 3. Extract text
    # 4. Generate scheme JSON
    # 5. Simplify text
    # 6. Translate (if needed)
    # 7. Generate audio
    # 8. Generate poster
    # 9. Generate video
    # 10. Upload all outputs to S3
    # 11. Update job status
    pass
```

### Step 5: Implement Status Lambda

Create `AI-for-Bharat/lambda/status/handler.py`:

```python
def lambda_handler(event, context):
    # 1. Extract job_id from path parameters
    # 2. Query DynamoDB
    # 3. Generate pre-signed URLs for outputs
    # 4. Return job status and links
    pass
```

### Step 6: Deploy to AWS

```bash
cd AI-for-Bharat/aws-infrastructure
sam build
sam deploy --guided
```

### Step 7: Update Frontend

Modify `AI-for-Bharat/AI BHARATH(INDIA)/main.py`:
- Replace synchronous processing with API calls
- Add polling for job status
- Display poster and video outputs

## Testing Strategy

### Local Testing

1. Test individual modules:
```python
# Test text extraction
from lambda.shared.text_extractor import extract_text_from_pdf_bytes
text = extract_text_from_pdf_bytes(pdf_bytes)

# Test simplification
from lambda.shared.simplifier import simplify_text
simple = simplify_text(text, language='en')
```

2. Test Lambda functions locally:
```bash
sam local invoke UploadFunction --event events/upload.json
sam local invoke ProcessorFunction --event events/process.json
```

### Integration Testing

1. Deploy to dev environment
2. Upload test PDF through API
3. Poll status endpoint
4. Verify all outputs are generated
5. Test with all 5 languages

## Deployment Checklist

- [ ] All Lambda functions implemented
- [ ] All shared modules completed
- [ ] SAM template validated
- [ ] Local testing passed
- [ ] Deploy to dev environment
- [ ] Integration tests passed
- [ ] Deploy to staging
- [ ] User acceptance testing
- [ ] Deploy to production

## Troubleshooting

### Lambda Timeout
- Increase timeout in template.yaml
- Optimize processing code
- Consider using ECS for long-running tasks

### Memory Issues
- Increase memory allocation
- Optimize image/video processing
- Use streaming where possible

### Dependency Issues
- Ensure all dependencies in requirements.txt
- Use Lambda layers for large dependencies
- Test with sam build

## Cost Optimization

1. Use S3 lifecycle policies (already configured)
2. Set DynamoDB to on-demand billing (already configured)
3. Monitor Lambda execution times
4. Implement caching for repeated PDFs
5. Use CloudWatch alarms for cost thresholds

## Support

For issues:
1. Check CloudWatch Logs
2. Review SAM deployment output
3. Test locally with sam local
4. Check AWS service quotas

## References

- AWS SAM Documentation: https://docs.aws.amazon.com/serverless-application-model/
- Pillow Documentation: https://pillow.readthedocs.io/
- MoviePy Documentation: https://zulko.github.io/moviepy/
- gTTS Documentation: https://gtts.readthedocs.io/
