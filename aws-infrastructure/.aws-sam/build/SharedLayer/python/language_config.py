"""
Language Configuration System for AI Bharat

This module provides centralized language configuration for all 17 supported Indian languages,
including mappings for AWS Polly voices, AWS Translate codes, fonts, and scripts.
"""

from dataclasses import dataclass
from typing import Dict, Optional
from enum import Enum


class Script(Enum):
    """Indian scripts supported by the system"""
    DEVANAGARI = "devanagari"
    TAMIL = "tamil"
    TELUGU = "telugu"
    KANNADA = "kannada"
    MALAYALAM = "malayalam"
    BENGALI = "bengali"
    GUJARATI = "gujarati"
    GURMUKHI = "gurmukhi"
    ARABIC = "arabic"
    ORIYA = "oriya"
    LATIN = "latin"


@dataclass
class LanguageDefinition:
    """Complete language configuration"""
    code: str  # ISO 639-1 or extended code
    name: str
    native_name: str
    script: Script
    polly_voice_id: str
    polly_engine: str  # "neural" or "standard"
    polly_language_code: str  # AWS Polly LanguageCode parameter (e.g., "en-US", "hi-IN")
    translate_code: str  # AWS Translate language code
    font_family: str  # Noto Sans variant
    rtl: bool = False  # Right-to-left script


class LanguageRegistry:
    """Central registry for all language configurations"""
    
    LANGUAGES: Dict[str, LanguageDefinition] = {
        "en": LanguageDefinition(
            code="en",
            name="English",
            native_name="English",
            script=Script.LATIN,
            polly_voice_id="Joanna",
            polly_engine="neural",
            polly_language_code="en-US",
            translate_code="en",
            font_family="NotoSans-Regular.ttf"
        ),
        "hi": LanguageDefinition(
            code="hi",
            name="Hindi",
            native_name="हिन्दी",
            script=Script.DEVANAGARI,
            polly_voice_id="Aditi",
            polly_engine="standard",  # Changed from neural - Aditi only supports standard
            polly_language_code="hi-IN",
            translate_code="hi",
            font_family="NotoSansDevanagari-Regular.ttf"
        ),
        "ta": LanguageDefinition(
            code="ta",
            name="Tamil",
            native_name="தமிழ்",
            script=Script.TAMIL,
            polly_voice_id="Aditi",  # Valluvar doesn't exist - using Aditi with hi-IN
            polly_engine="standard",
            polly_language_code="hi-IN",  # ta-IN doesn't exist - using hi-IN
            translate_code="ta",
            font_family="NotoSansTamil-Regular.ttf"
        ),
        "te": LanguageDefinition(
            code="te",
            name="Telugu",
            native_name="తెలుగు",
            script=Script.TELUGU,
            polly_voice_id="Aditi",  # Subrahmanyam doesn't exist - using Aditi with hi-IN
            polly_engine="standard",
            polly_language_code="hi-IN",  # te-IN doesn't exist - using hi-IN
            translate_code="te",
            font_family="NotoSansTelugu-Regular.ttf"
        ),
        "kn": LanguageDefinition(
            code="kn",
            name="Kannada",
            native_name="ಕನ್ನಡ",
            script=Script.KANNADA,
            polly_voice_id="Aditi",
            polly_engine="standard",
            polly_language_code="hi-IN",  # kn-IN doesn't exist - using hi-IN
            translate_code="kn",
            font_family="NotoSansKannada-Regular.ttf"
        ),
        "ml": LanguageDefinition(
            code="ml",
            name="Malayalam",
            native_name="മലയാളം",
            script=Script.MALAYALAM,
            polly_voice_id="Aditi",
            polly_engine="standard",
            polly_language_code="hi-IN",  # ml-IN doesn't exist - using hi-IN
            translate_code="ml",
            font_family="NotoSansMalayalam-Regular.ttf"
        ),
        "bn": LanguageDefinition(
            code="bn",
            name="Bengali",
            native_name="বাংলা",
            script=Script.BENGALI,
            polly_voice_id="Kajal",
            polly_engine="neural",
            polly_language_code="bn-IN",
            translate_code="bn",
            font_family="NotoSansBengali-Regular.ttf"
        ),
        "gu": LanguageDefinition(
            code="gu",
            name="Gujarati",
            native_name="ગુજરાતી",
            script=Script.GUJARATI,
            polly_voice_id="Kajal",
            polly_engine="neural",
            polly_language_code="gu-IN",
            translate_code="gu",
            font_family="NotoSansGujarati-Regular.ttf"
        ),
        "mr": LanguageDefinition(
            code="mr",
            name="Marathi",
            native_name="मराठी",
            script=Script.DEVANAGARI,
            polly_voice_id="Aditi",
            polly_engine="standard",
            polly_language_code="hi-IN",  # mr-IN doesn't exist - using hi-IN
            translate_code="mr",
            font_family="NotoSansDevanagari-Regular.ttf"
        ),
        "pa": LanguageDefinition(
            code="pa",
            name="Punjabi",
            native_name="ਪੰਜਾਬੀ",
            script=Script.GURMUKHI,
            polly_voice_id="Aditi",
            polly_engine="neural",
            polly_language_code="pa-IN",
            translate_code="pa",
            font_family="NotoSansGurmukhi-Regular.ttf"
        ),
        "ur": LanguageDefinition(
            code="ur",
            name="Urdu",
            native_name="اردو",
            script=Script.ARABIC,
            polly_voice_id="Zeina",
            polly_engine="standard",
            polly_language_code="arb",
            translate_code="ur",
            font_family="NotoSansArabic-Regular.ttf",
            rtl=True
        ),
        "or": LanguageDefinition(
            code="or",
            name="Odia",
            native_name="ଓଡ଼ିଆ",
            script=Script.ORIYA,
            polly_voice_id="Kajal",
            polly_engine="neural",
            polly_language_code="or-IN",
            translate_code="or",
            font_family="NotoSansOriya-Regular.ttf"
        ),
        "sa": LanguageDefinition(
            code="sa",
            name="Sanskrit",
            native_name="संस्कृतम्",
            script=Script.DEVANAGARI,
            polly_voice_id="Aditi",
            polly_engine="neural",
            polly_language_code="hi-IN",
            translate_code="hi",  # Fallback to Hindi for translation
            font_family="NotoSansDevanagari-Regular.ttf"
        ),
        "ks": LanguageDefinition(
            code="ks",
            name="Kashmiri",
            native_name="کٲشُر",
            script=Script.ARABIC,
            polly_voice_id="Zeina",
            polly_engine="standard",
            polly_language_code="arb",
            translate_code="ur",  # Fallback to Urdu for translation
            font_family="NotoSansArabic-Regular.ttf",
            rtl=True
        ),
        "hi-HR": LanguageDefinition(
            code="hi-HR",
            name="Haryanvi",
            native_name="हरियाणवी",
            script=Script.DEVANAGARI,
            polly_voice_id="Aditi",
            polly_engine="neural",
            polly_language_code="hi-IN",
            translate_code="hi",  # Fallback to Hindi for translation
            font_family="NotoSansDevanagari-Regular.ttf"
        ),
        "brx": LanguageDefinition(
            code="brx",
            name="Bodo",
            native_name="बड़ो",
            script=Script.DEVANAGARI,
            polly_voice_id="Aditi",
            polly_engine="neural",
            polly_language_code="hi-IN",
            translate_code="hi",  # Fallback to Hindi for translation
            font_family="NotoSansDevanagari-Regular.ttf"
        ),
        "mni": LanguageDefinition(
            code="mni",
            name="Manipuri",
            native_name="মৈতৈলোন্",
            script=Script.BENGALI,
            polly_voice_id="Kajal",
            polly_engine="standard",
            polly_language_code="bn-IN",
            translate_code="bn",  # Fallback to Bengali for translation
            font_family="NotoSansBengali-Regular.ttf"
        ),
    }
    
    @classmethod
    def get(cls, code: str) -> Optional[LanguageDefinition]:
        """
        Get language definition by code
        
        Args:
            code: Language code (e.g., 'en', 'hi', 'ta')
            
        Returns:
            LanguageDefinition if found, None otherwise
        """
        return cls.LANGUAGES.get(code)
    
    @classmethod
    def get_all_codes(cls) -> list:
        """
        Get all supported language codes
        
        Returns:
            List of language codes
        """
        return list(cls.LANGUAGES.keys())
    
    @classmethod
    def validate_code(cls, code: str) -> bool:
        """
        Check if language code is supported
        
        Args:
            code: Language code to validate
            
        Returns:
            True if supported, False otherwise
        """
        return code in cls.LANGUAGES
    
    @classmethod
    def get_all_languages(cls) -> Dict[str, LanguageDefinition]:
        """
        Get all language definitions
        
        Returns:
            Dictionary of all language definitions
        """
        return cls.LANGUAGES.copy()
