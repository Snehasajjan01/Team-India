# Noto Sans Fonts for Multilingual Support

This directory contains Noto Sans font files required for rendering text in all 17 supported Indian languages.

## Font Files

| Font File | Script | Languages Supported |
|-----------|--------|---------------------|
| NotoSans-Regular.ttf | Latin | English |
| NotoSansDevanagari-Regular.ttf | Devanagari | Hindi, Marathi, Sanskrit, Haryanvi, Bodo |
| NotoSansTamil-Regular.ttf | Tamil | Tamil |
| NotoSansTelugu-Regular.ttf | Telugu | Telugu |
| NotoSansKannada-Regular.ttf | Kannada | Kannada |
| NotoSansMalayalam-Regular.ttf | Malayalam | Malayalam |
| NotoSansBengali-Regular.ttf | Bengali | Bengali, Manipuri |
| NotoSansGujarati-Regular.ttf | Gujarati | Gujarati |
| NotoSansGurmukhi-Regular.ttf | Gurmukhi | Punjabi |
| NotoSansArabic-Regular.ttf | Arabic | Urdu, Kashmiri |
| NotoSansOriya-Regular.ttf | Oriya | Odia |

## Total Languages Supported

These 11 font files enable proper Unicode rendering for all 17 Indian languages:
1. English (en)
2. Hindi (hi)
3. Kannada (kn)
4. Tamil (ta)
5. Telugu (te)
6. Marathi (mr)
7. Malayalam (ml)
8. Gujarati (gu)
9. Bengali (bn)
10. Sanskrit (sa)
11. Kashmiri (ks)
12. Punjabi (pa)
13. Urdu (ur)
14. Odia (or)
15. Haryanvi (hi-HR)
16. Bodo (brx)
17. Manipuri (mni)

## License

All Noto Sans fonts are licensed under the SIL Open Font License, Version 1.1.
- License: https://scripts.sil.org/OFL
- Noto is a trademark of Google Inc.

## Source

Fonts downloaded from:
- Google Fonts CDN (fonts.gstatic.com)
- OpenMapTiles Fonts Repository (github.com/openmaptiles/fonts)

## Lambda Layer Structure

This directory is structured as a Lambda Layer that will be deployed to AWS Lambda:

```
layers/fonts/
├── fonts/                    # Will be mounted at /opt/fonts/ in Lambda
│   ├── NotoSans-Regular.ttf
│   ├── NotoSansArabic-Regular.ttf
│   ├── NotoSansBengali-Regular.ttf
│   ├── NotoSansDevanagari-Regular.ttf
│   ├── NotoSansGujarati-Regular.ttf
│   ├── NotoSansGurmukhi-Regular.ttf
│   ├── NotoSansKannada-Regular.ttf
│   ├── NotoSansMalayalam-Regular.ttf
│   ├── NotoSansOriya-Regular.ttf
│   ├── NotoSansTamil-Regular.ttf
│   └── NotoSansTelugu-Regular.ttf
└── README.md
```

### How Lambda Layers Work

When this layer is attached to a Lambda function:
1. The `fonts/` directory contents are extracted to `/opt/fonts/` in the Lambda execution environment
2. The EnhancedPosterGenerator accesses fonts at `/opt/fonts/NotoSans*.ttf`
3. The FONT_DIRECTORY environment variable should be set to `/opt/fonts`

### Deployment

The layer is defined in the SAM template (`aws-infrastructure/template.yaml`):

```yaml
FontsLayer:
  Type: AWS::Serverless::LayerVersion
  Properties:
    LayerName: ai-bharat-fonts
    Description: Noto Sans fonts for multilingual rendering
    ContentUri: ../layers/fonts/
    CompatibleRuntimes:
      - python3.11
```

The layer is attached to the ProcessorFunction:

```yaml
ProcessorFunction:
  Properties:
    Layers:
      - !Ref FontsLayer
    Environment:
      Variables:
        FONT_DIRECTORY: /opt/fonts
```

### Usage in Code

The EnhancedPosterGenerator loads fonts from the layer:

```python
font_directory = os.environ.get('FONT_DIRECTORY', '/opt/fonts')
font_path = os.path.join(font_directory, 'NotoSansDevanagari-Regular.ttf')
font = ImageFont.truetype(font_path, size)
```

## Download Scripts

- `download_fonts.py` - Main script to download fonts from Google Fonts CDN
- `download_missing_fonts.py` - Backup script for fonts not available on primary CDN

## Verification

All 11 font files have been successfully downloaded and verified:
- Total files: 11 TTF files
- Total size: ~1.4 MB
- All files are valid TrueType fonts
