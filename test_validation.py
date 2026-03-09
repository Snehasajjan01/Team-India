#!/usr/bin/env python3
"""
Test script for validate_unicode_range() and validate_language_content() functions
"""

import sys
import os

# Add the lambda/processor directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'lambda', 'processor'))

from language_config import Script, LanguageRegistry

# Import the validation functions
from handler import validate_unicode_range, validate_language_content


def test_validate_unicode_range():
    """Test the validate_unicode_range function"""
    print("\n=== Testing validate_unicode_range() ===\n")
    
    # Test 1: Kannada text
    kannada_text = "ಪ್ರಧಾನ ಮಂತ್ರಿ ಆವಾಸ ಯೋಜನೆ"
    result = validate_unicode_range(kannada_text, Script.KANNADA)
    print(f"Test 1 - Kannada text: {'PASS' if result else 'FAIL'}")
    assert result, "Kannada text should validate for Kannada script"
    
    # Test 2: Hindi text
    hindi_text = "प्रधान मंत्री आवास योजना"
    result = validate_unicode_range(hindi_text, Script.DEVANAGARI)
    print(f"Test 2 - Hindi text: {'PASS' if result else 'FAIL'}")
    assert result, "Hindi text should validate for Devanagari script"
    
    # Test 3: Tamil text
    tamil_text = "பிரதம மந்திரி வீட்டு வசதி திட்டம்"
    result = validate_unicode_range(tamil_text, Script.TAMIL)
    print(f"Test 3 - Tamil text: {'PASS' if result else 'FAIL'}")
    assert result, "Tamil text should validate for Tamil script"
    
    # Test 4: English text should NOT validate for Kannada
    english_text = "Prime Minister Housing Scheme"
    result = validate_unicode_range(english_text, Script.KANNADA)
    print(f"Test 4 - English text for Kannada: {'PASS' if not result else 'FAIL'}")
    assert not result, "English text should NOT validate for Kannada script"
    
    # Test 5: Mixed text with majority Kannada
    mixed_text = "ಪ್ರಧಾನ ಮಂತ್ರಿ ಆವಾಸ ಯೋಜನೆ (Prime Minister Housing Scheme)"
    result = validate_unicode_range(mixed_text, Script.KANNADA)
    print(f"Test 5 - Mixed text with majority Kannada: {'PASS' if result else 'FAIL'}")
    # This might pass or fail depending on the ratio
    
    # Test 6: Empty text
    result = validate_unicode_range("", Script.KANNADA)
    print(f"Test 6 - Empty text: {'PASS' if not result else 'FAIL'}")
    assert not result, "Empty text should NOT validate"
    
    print("\n✓ All validate_unicode_range tests passed!\n")


def test_validate_language_content():
    """Test the validate_language_content function"""
    print("\n=== Testing validate_language_content() ===\n")
    
    # Test 1: Valid Kannada scheme
    kannada_scheme = {
        'language': 'kn',
        'scheme_name': 'ಪ್ರಧಾನ ಮಂತ್ರಿ ಆವಾಸ ಯೋಜನೆ',
        'description': 'ಪ್ರಧಾನ ಮಂತ್ರಿ ಆವಾಸ ಯೋಜನೆ ಎಲ್ಲಾ ನಾಗರಿಕರಿಗೆ ಕೈಗೆಟುಕುವ ವಸತಿ ಒದಗಿಸುವ ಗುರಿಯನ್ನು ಹೊಂದಿದೆ.'
    }
    result = validate_language_content(kannada_scheme, 'kn')
    print(f"Test 1 - Valid Kannada scheme: {'PASS' if result else 'FAIL'}")
    assert result, "Valid Kannada scheme should pass validation"
    
    # Test 2: Invalid - English content with Kannada language code
    invalid_scheme = {
        'language': 'kn',
        'scheme_name': 'Prime Minister Housing Scheme',
        'description': 'The Prime Minister Housing Scheme aims to provide affordable housing for all citizens.'
    }
    result = validate_language_content(invalid_scheme, 'kn')
    print(f"Test 2 - English content with Kannada code: {'PASS' if not result else 'FAIL'}")
    assert not result, "English content should NOT validate for Kannada"
    
    # Test 3: Valid Hindi scheme
    hindi_scheme = {
        'language': 'hi',
        'scheme_name': 'प्रधान मंत्री आवास योजना',
        'description': 'प्रधान मंत्री आवास योजना सभी नागरिकों के लिए किफायती आवास प्रदान करने का लक्ष्य रखती है।'
    }
    result = validate_language_content(hindi_scheme, 'hi')
    print(f"Test 3 - Valid Hindi scheme: {'PASS' if result else 'FAIL'}")
    assert result, "Valid Hindi scheme should pass validation"
    
    # Test 4: Language mismatch
    mismatch_scheme = {
        'language': 'hi',
        'scheme_name': 'ಪ್ರಧಾನ ಮಂತ್ರಿ ಆವಾಸ ಯೋಜನೆ',
        'description': 'ಪ್ರಧಾನ ಮಂತ್ರಿ ಆವಾಸ ಯೋಜನೆ ಎಲ್ಲಾ ನಾಗರಿಕರಿಗೆ ಕೈಗೆಟುಕುವ ವಸತಿ ಒದಗಿಸುವ ಗುರಿಯನ್ನು ಹೊಂದಿದೆ.'
    }
    result = validate_language_content(mismatch_scheme, 'kn')
    print(f"Test 4 - Language field mismatch: {'PASS' if not result else 'FAIL'}")
    assert not result, "Language field mismatch should fail validation"
    
    # Test 5: Empty description
    empty_scheme = {
        'language': 'kn',
        'scheme_name': 'ಪ್ರಧಾನ ಮಂತ್ರಿ ಆವಾಸ ಯೋಜನೆ',
        'description': ''
    }
    result = validate_language_content(empty_scheme, 'kn')
    print(f"Test 5 - Empty description: {'PASS' if not result else 'FAIL'}")
    assert not result, "Empty description should fail validation"
    
    # Test 6: Valid English scheme
    english_scheme = {
        'language': 'en',
        'scheme_name': 'Prime Minister Housing Scheme',
        'description': 'The Prime Minister Housing Scheme aims to provide affordable housing for all citizens.'
    }
    result = validate_language_content(english_scheme, 'en')
    print(f"Test 6 - Valid English scheme: {'PASS' if result else 'FAIL'}")
    assert result, "Valid English scheme should pass validation"
    
    print("\n✓ All validate_language_content tests passed!\n")


if __name__ == '__main__':
    try:
        test_validate_unicode_range()
        test_validate_language_content()
        print("\n" + "="*50)
        print("✓ ALL TESTS PASSED!")
        print("="*50 + "\n")
    except AssertionError as e:
        print(f"\n✗ TEST FAILED: {e}\n")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ ERROR: {e}\n")
        import traceback
        traceback.print_exc()
        sys.exit(1)
