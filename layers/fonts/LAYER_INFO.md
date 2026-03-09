# Lambda Layer Deployment Information

## Layer Name
`ai-bharat-fonts`

## Description
Noto Sans fonts for multilingual rendering in all 17 supported Indian languages

## Compatible Runtimes
- python3.11

## Layer Size
- Uncompressed: ~1.4 MB
- Compressed (ZIP): ~1.0 MB (estimated)

## Directory Structure

When deployed, the layer provides fonts at `/opt/fonts/` in the Lambda execution environment:

```
/opt/
└── fonts/
    ├── NotoSans-Regular.ttf
    ├── NotoSansArabic-Regular.ttf
    ├── NotoSansBengali-Regular.ttf
    ├── NotoSansDevanagari-Regular.ttf
    ├── NotoSansGujarati-Regular.ttf
    ├── NotoSansGurmukhi-Regular.ttf
    ├── NotoSansKannada-Regular.ttf
    ├── NotoSansMalayalam-Regular.ttf
    ├── NotoSansOriya-Regular.ttf
    ├── NotoSansTamil-Regular.ttf
    └── NotoSansTelugu-Regular.ttf
```

## Deployment Methods

### Method 1: AWS SAM (Recommended)

The layer is automatically deployed when you run `sam deploy`:

```bash
cd aws-infrastructure
sam build
sam deploy
```

SAM will:
1. Package the `layers/fonts/` directory
2. Upload it to S3
3. Create the Lambda Layer
4. Attach it to the ProcessorFunction

### Method 2: AWS CLI

Manual deployment using AWS CLI:

```bash
# Create a ZIP package
cd layers/fonts
zip -r fonts-layer.zip fonts/

# Create the layer
aws lambda publish-layer-version \
  --layer-name ai-bharat-fonts \
  --description "Noto Sans fonts for multilingual rendering" \
  --zip-file fileb://fonts-layer.zip \
  --compatible-runtimes python3.11

# Note the LayerVersionArn from the output
# Example: arn:aws:lambda:us-east-1:123456789012:layer:ai-bharat-fonts:1

# Attach to Lambda function
aws lambda update-function-configuration \
  --function-name ai-bharat-processor \
  --layers arn:aws:lambda:us-east-1:123456789012:layer:ai-bharat-fonts:1
```

### Method 3: AWS Console

1. Go to AWS Lambda Console
2. Navigate to "Layers" in the left sidebar
3. Click "Create layer"
4. Enter layer name: `ai-bharat-fonts`
5. Upload the ZIP file created above
6. Select compatible runtime: Python 3.11
7. Click "Create"
8. Go to your Lambda function
9. Scroll to "Layers" section
10. Click "Add a layer"
11. Select "Custom layers"
12. Choose `ai-bharat-fonts`
13. Click "Add"

## Environment Variables

The Lambda function using this layer should have:

```yaml
Environment:
  Variables:
    FONT_DIRECTORY: /opt/fonts
```

## Usage in Code

```python
import os
from PIL import ImageFont

# Get font directory from environment
font_dir = os.environ.get('FONT_DIRECTORY', '/opt/fonts')

# Load a font
font_path = os.path.join(font_dir, 'NotoSansDevanagari-Regular.ttf')
font = ImageFont.truetype(font_path, size=32)
```

## Verification

To verify the layer is working in Lambda:

```python
import os

def lambda_handler(event, context):
    font_dir = '/opt/fonts'
    
    # Check if directory exists
    if os.path.exists(font_dir):
        # List all font files
        fonts = [f for f in os.listdir(font_dir) if f.endswith('.ttf')]
        return {
            'statusCode': 200,
            'body': {
                'message': 'Fonts layer loaded successfully',
                'font_count': len(fonts),
                'fonts': fonts
            }
        }
    else:
        return {
            'statusCode': 500,
            'body': {
                'error': 'Fonts directory not found'
            }
        }
```

## Layer Limits

AWS Lambda Layer limits:
- Maximum layer size (uncompressed): 250 MB
- Maximum number of layers per function: 5
- Current layer size: ~1.4 MB ✓

## Updates

To update the layer:
1. Modify font files in `layers/fonts/fonts/`
2. Run `sam build && sam deploy`
3. SAM will create a new layer version
4. The Lambda function will automatically use the new version

## Troubleshooting

### Fonts not found in Lambda

**Problem**: Lambda function can't find fonts at `/opt/fonts/`

**Solutions**:
1. Verify layer is attached to function
2. Check FONT_DIRECTORY environment variable
3. Verify layer structure has `fonts/` directory at root
4. Check CloudWatch logs for file path errors

### Font rendering issues

**Problem**: Text not rendering correctly

**Solutions**:
1. Verify correct font file for the script
2. Check font file is not corrupted
3. Ensure PIL/Pillow is installed with FreeType support
4. Test font loading locally first

### Layer size too large

**Problem**: Layer exceeds size limits

**Solutions**:
1. Remove unused font files
2. Use font subsetting to reduce file sizes
3. Split into multiple layers if needed

## Related Files

- `README.md` - Font documentation and license information
- `download_fonts.py` - Script to download fonts
- `download_missing_fonts.py` - Backup download script
- `../../aws-infrastructure/template.yaml` - SAM template with layer definition
- `../../lambda/shared/enhanced_poster_generator.py` - Code that uses the fonts
- `../../lambda/shared/language_config.py` - Language-to-font mappings
