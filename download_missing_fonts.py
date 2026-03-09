#!/usr/bin/env python3
"""
Script to download the two missing Noto Sans fonts
Downloads from alternative sources
"""

import os
import urllib.request
import sys

# Create fonts directory
fonts_dir = "layers/fonts"
os.makedirs(fonts_dir, exist_ok=True)

# Define the two missing fonts with alternative URLs
# Using GitHub raw URLs from openmaptiles/fonts repository
fonts = {
    "NotoSansDevanagari-Regular.ttf": "https://github.com/openmaptiles/fonts/raw/master/noto-sans/NotoSansDevanagari-Regular.ttf",
    "NotoSansGurmukhi-Regular.ttf": "https://github.com/openmaptiles/fonts/raw/master/noto-sans/NotoSansGurmukhi-Regular.ttf",
}

print("Downloading missing fonts...\n")

success_count = 0
fail_count = 0

for filename, url in fonts.items():
    output_path = os.path.join(fonts_dir, filename)
    
    print(f"Downloading {filename}...")
    print(f"  From: {url}")
    
    try:
        # Download the font file
        urllib.request.urlretrieve(url, output_path)
        
        # Verify file was downloaded and has content
        if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
            file_size_kb = os.path.getsize(output_path) / 1024
            print(f"  ✓ Success - Downloaded {filename} ({file_size_kb:.2f} KB)")
            success_count += 1
        else:
            print(f"  ✗ Failed - File is empty or not created")
            fail_count += 1
    except Exception as e:
        print(f"  ✗ Failed - {str(e)}")
        fail_count += 1
    
    print()

print("=" * 50)
print("Download Summary:")
print(f"  Successful: {success_count}")
print(f"  Failed: {fail_count}")
print("=" * 50)

if success_count == 2:
    print("\nAll missing fonts downloaded successfully!")
    print("Total fonts in layers/fonts directory: 11")
    sys.exit(0)
else:
    print("\nSome fonts failed to download.")
    sys.exit(1)
