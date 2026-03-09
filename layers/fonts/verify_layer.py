#!/usr/bin/env python3
"""
Verification script for the fonts Lambda Layer.

This script verifies:
1. All required font files are present
2. Font files are valid TrueType fonts
3. Directory structure is correct for Lambda Layer deployment
4. Font files can be loaded by PIL/Pillow
"""

import os
import sys
from pathlib import Path

# Required font files
REQUIRED_FONTS = [
    'NotoSans-Regular.ttf',
    'NotoSansArabic-Regular.ttf',
    'NotoSansBengali-Regular.ttf',
    'NotoSansDevanagari-Regular.ttf',
    'NotoSansGujarati-Regular.ttf',
    'NotoSansGurmukhi-Regular.ttf',
    'NotoSansKannada-Regular.ttf',
    'NotoSansMalayalam-Regular.ttf',
    'NotoSansOriya-Regular.ttf',
    'NotoSansTamil-Regular.ttf',
    'NotoSansTelugu-Regular.ttf',
]

def verify_directory_structure():
    """Verify the Lambda Layer directory structure."""
    print("Verifying directory structure...")
    
    layer_root = Path(__file__).parent
    fonts_dir = layer_root / 'fonts'
    
    if not fonts_dir.exists():
        print("❌ ERROR: fonts/ directory not found")
        return False
    
    if not fonts_dir.is_dir():
        print("❌ ERROR: fonts/ is not a directory")
        return False
    
    print("✓ fonts/ directory exists")
    return True

def verify_font_files():
    """Verify all required font files are present."""
    print("\nVerifying font files...")
    
    layer_root = Path(__file__).parent
    fonts_dir = layer_root / 'fonts'
    
    missing_fonts = []
    found_fonts = []
    
    for font_name in REQUIRED_FONTS:
        font_path = fonts_dir / font_name
        if font_path.exists():
            found_fonts.append(font_name)
            print(f"✓ {font_name} found ({font_path.stat().st_size:,} bytes)")
        else:
            missing_fonts.append(font_name)
            print(f"❌ {font_name} NOT FOUND")
    
    if missing_fonts:
        print(f"\n❌ ERROR: {len(missing_fonts)} font(s) missing:")
        for font in missing_fonts:
            print(f"  - {font}")
        return False
    
    print(f"\n✓ All {len(REQUIRED_FONTS)} required fonts found")
    return True

def verify_font_validity():
    """Verify fonts can be loaded by PIL/Pillow."""
    print("\nVerifying font validity with PIL/Pillow...")
    
    try:
        from PIL import ImageFont
    except ImportError:
        print("⚠ WARNING: PIL/Pillow not installed, skipping font loading test")
        print("  Install with: pip install Pillow")
        return True
    
    layer_root = Path(__file__).parent
    fonts_dir = layer_root / 'fonts'
    
    invalid_fonts = []
    
    for font_name in REQUIRED_FONTS:
        font_path = fonts_dir / font_name
        try:
            # Try to load the font at size 32
            font = ImageFont.truetype(str(font_path), 32)
            print(f"✓ {font_name} loaded successfully")
        except Exception as e:
            invalid_fonts.append((font_name, str(e)))
            print(f"❌ {font_name} failed to load: {e}")
    
    if invalid_fonts:
        print(f"\n❌ ERROR: {len(invalid_fonts)} font(s) invalid:")
        for font, error in invalid_fonts:
            print(f"  - {font}: {error}")
        return False
    
    print(f"\n✓ All {len(REQUIRED_FONTS)} fonts are valid and loadable")
    return True

def calculate_layer_size():
    """Calculate total size of the layer."""
    print("\nCalculating layer size...")
    
    layer_root = Path(__file__).parent
    fonts_dir = layer_root / 'fonts'
    
    total_size = 0
    for font_name in REQUIRED_FONTS:
        font_path = fonts_dir / font_name
        if font_path.exists():
            total_size += font_path.stat().st_size
    
    size_mb = total_size / (1024 * 1024)
    print(f"Total layer size: {total_size:,} bytes ({size_mb:.2f} MB)")
    
    # AWS Lambda layer limit is 250 MB uncompressed
    if size_mb > 250:
        print("❌ ERROR: Layer size exceeds AWS Lambda limit of 250 MB")
        return False
    
    print(f"✓ Layer size is within AWS Lambda limit (250 MB)")
    return True

def print_deployment_info():
    """Print deployment information."""
    print("\n" + "="*60)
    print("DEPLOYMENT INFORMATION")
    print("="*60)
    print("\nLayer Structure:")
    print("  layers/fonts/")
    print("  └── fonts/")
    print("      ├── NotoSans-Regular.ttf")
    print("      ├── NotoSansArabic-Regular.ttf")
    print("      └── ... (11 font files total)")
    print("\nIn Lambda Environment:")
    print("  /opt/fonts/")
    print("  ├── NotoSans-Regular.ttf")
    print("  ├── NotoSansArabic-Regular.ttf")
    print("  └── ... (11 font files total)")
    print("\nEnvironment Variable:")
    print("  FONT_DIRECTORY=/opt/fonts")
    print("\nDeployment Command:")
    print("  cd aws-infrastructure")
    print("  sam build")
    print("  sam deploy")
    print("\n" + "="*60)

def main():
    """Run all verification checks."""
    print("="*60)
    print("FONTS LAMBDA LAYER VERIFICATION")
    print("="*60)
    
    checks = [
        ("Directory Structure", verify_directory_structure),
        ("Font Files", verify_font_files),
        ("Font Validity", verify_font_validity),
        ("Layer Size", calculate_layer_size),
    ]
    
    results = []
    for check_name, check_func in checks:
        try:
            result = check_func()
            results.append((check_name, result))
        except Exception as e:
            print(f"\n❌ ERROR in {check_name}: {e}")
            results.append((check_name, False))
    
    # Print summary
    print("\n" + "="*60)
    print("VERIFICATION SUMMARY")
    print("="*60)
    
    all_passed = True
    for check_name, result in results:
        status = "✓ PASS" if result else "❌ FAIL"
        print(f"{status}: {check_name}")
        if not result:
            all_passed = False
    
    if all_passed:
        print("\n✓ All checks passed! Layer is ready for deployment.")
        print_deployment_info()
        return 0
    else:
        print("\n❌ Some checks failed. Please fix the issues above.")
        return 1

if __name__ == '__main__':
    sys.exit(main())
