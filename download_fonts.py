#!/usr/bin/env python3
"""
Script to download Noto Sans fonts for multilingual support
Downloads fonts directly from fonts.gstatic.com (Google's CDN)
"""

import os
import urllib.request
import sys

# Create fonts directory
fonts_dir = "layers/fonts"
os.makedirs(fonts_dir, exist_ok=True)
print(f"Created directory: {fonts_dir}\n")

# Define font download URLs from fonts.gstatic.com
# These URLs are from Google's font CDN and are stable
fonts = {
    "NotoSans-Regular.ttf": "https://fonts.gstatic.com/s/notosans/v36/o-0mIpQlx3QUlC5A4PNB6Ryti20_6n1iPHjcz6L1SoM-jCpoiyD9A-9a6Vc.ttf",
    "NotoSansDevanagari-Regular.ttf": "https://fonts.gstatic.com/s/notosansdevanagari/v26/TuGUUVpzXI5FBtUq5a8bjKYTZjtRU6Sgv3NaV_SNmI0b8QQCQmHn6B2OHjbL_08AlXQky-AzoFoW4Ow.ttf",
    "NotoSansTamil-Regular.ttf": "https://fonts.gstatic.com/s/notosanstamil/v27/ieVc2YdFI3GCY6SyQy1KfStzYKZgzN1z4LKDbeZce-0429tBManUktuex7vGor0RqKDt_EvT.ttf",
    "NotoSansTelugu-Regular.ttf": "https://fonts.gstatic.com/s/notosanstelugu/v26/0FlxVOGZlE2Rrtr-HmgkMWJNjJ5_RyT8o8c7fHkeg-esVC5dzHkHIJQqrEntezbqQUbf-3v37w.ttf",
    "NotoSansKannada-Regular.ttf": "https://fonts.gstatic.com/s/notosanskannada/v26/8vIs7xs32H97qzQKnzfeXycxXZyUmySvZWItmf1fe6TVmgop9ndpS-BqHEyGrDvNzSIMLsPKrkY.ttf",
    "NotoSansMalayalam-Regular.ttf": "https://fonts.gstatic.com/s/notosansmalayalam/v26/sJoi3K5XjsSdcnzn071rL37lpAOsUThnDZIfPdbeSNzVakglNM-Qw8EaeB8Nss-_RuH9BFzEr6HxEA.ttf",
    "NotoSansBengali-Regular.ttf": "https://fonts.gstatic.com/s/notosansbengali/v20/Cn-SJsCGWQxOjaGwMQ6fIiMywrNJIky6nvd8BjzVMvJx2mcSPVFpVEqE-6KmsolKudCk8izI0lc.ttf",
    "NotoSansGujarati-Regular.ttf": "https://fonts.gstatic.com/s/notosansgujarati/v23/wlpWgx_HC1ti5ViekvcxnhMlCVo3f5pv17ivlzsUB14gg1TMR2Gw4VceEl7MA_ypFgPM_OdiEH0s.ttf",
    "NotoSansGurmukhi-Regular.ttf": "https://fonts.gstatic.com/s/notosansgurmukhi/v26/w8g9H3EvQP81sInb43inmyN9zZ7hb7ATbSWo4q8dJ74a3cVrYFQ_bogT0-gPeG1Oe_HvuFM.ttf",
    "NotoSansArabic-Regular.ttf": "https://fonts.gstatic.com/s/notosansarabic/v18/nwpxtLGrOAZMl5nJ_wfgRg3DrWFZWsnVBJ_sS6tlqHHFlhQ5l3sQWIHPqzCfyG2vu3CBFQLaig.ttf",
    "NotoSansOriya-Regular.ttf": "https://fonts.gstatic.com/s/notosansoriya/v27/AYCppXfzfccDCstK_hrjDyADv5e9748vhj3CJBLHIARtgD6TJQS0dJT5Ivj0fq_c6LhHBRe-.ttf",
}

print("Starting font downloads...\n")

success_count = 0
fail_count = 0
failed_fonts = []

for filename, url in fonts.items():
    output_path = os.path.join(fonts_dir, filename)
    
    print(f"Downloading {filename}...")
    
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
            failed_fonts.append(filename)
            fail_count += 1
    except Exception as e:
        print(f"  ✗ Failed - {str(e)}")
        failed_fonts.append(filename)
        fail_count += 1
    
    print()

print("=" * 50)
print("Download Summary:")
print(f"  Successful: {success_count}")
print(f"  Failed: {fail_count}")
print("=" * 50)

if fail_count > 0:
    print("\nFailed fonts:")
    for font in failed_fonts:
        print(f"  - {font}")
    print("\nSome fonts failed to download. Please check the URLs or try downloading manually.")
    sys.exit(1)
else:
    print("\nAll fonts downloaded successfully!")
    sys.exit(0)
