"""
Translation module for multi-language support
Adapted for Lambda with retry logic and error handling

DEPRECATED: This module is deprecated and should not be used.
Use translate_service.TranslateService instead, which provides AWS Translate-based
translation with support for all 17 Indian languages, caching, and batch operations.
"""
import logging
import time
import random
from typing import Optional

try:
    from deep_translator import GoogleTranslator
except ImportError:
    GoogleTranslator = None

logger = logging.getLogger(__name__)

# Deprecation warning
logger.warning(
    "translator.py is DEPRECATED. Use translate_service.TranslateService instead. "
    "This module will be removed in a future version."
)


class TranslationError(Exception):
    """Custom exception for translation errors"""
    pass


def translate_text(
    text: str,
    target_lang: str,
    source_lang: str = "auto",
    max_retries: int = 3
) -> str:
    """
    Translate text to target language with retry logic
    
    Args:
        text: Text to translate
        target_lang: Target language code (en, hi, kn, te, ta)
        source_lang: Source language code (auto for auto-detection)
        max_retries: Maximum number of retry attempts
        
    Returns:
        Translated text
        
    Raises:
        TranslationError: If translation fails after retries
    """
    if not text or not text.strip():
        return ""
    
    cleaned = " ".join(text.split()).strip()
    
    # If target and source are the same, no translation needed
    if target_lang == source_lang:
        return cleaned
    
    # If GoogleTranslator is not available, return original text
    if GoogleTranslator is None:
        logger.warning("GoogleTranslator not available, returning original text")
        return cleaned
    
    # Validate language codes
    valid_langs = ['en', 'hi', 'kn', 'te', 'ta', 'auto']
    if target_lang not in valid_langs:
        raise TranslationError(f"Invalid target language: {target_lang}")
    
    for attempt in range(max_retries):
        try:
            translator = GoogleTranslator(source=source_lang, target=target_lang)
            translated = translator.translate(cleaned)
            
            if translated:
                logger.info(f"Translated text from {source_lang} to {target_lang}")
                return translated
            else:
                logger.warning(f"Translation returned empty result")
                return cleaned
                
        except Exception as e:
            logger.warning(f"Translation attempt {attempt + 1} failed: {e}")
            
            if attempt < max_retries - 1:
                # Exponential backoff with jitter
                delay = min(1.0 * (2 ** attempt), 10.0)
                jitter = delay * 0.1 * (2 * random.random() - 1)
                sleep_time = delay + jitter
                time.sleep(sleep_time)
            else:
                logger.error(f"Translation failed after {max_retries} attempts")
                # Return original text instead of raising error
                return cleaned
    
    return cleaned


def translate_schema(
    schema: dict,
    target_lang: str,
    source_lang: str = "auto"
) -> dict:
    """
    Translate all text fields in schema to target language
    
    Args:
        schema: Scheme JSON data
        target_lang: Target language code
        source_lang: Source language code
        
    Returns:
        Schema with translated fields
    """
    translated_schema = schema.copy()
    
    # Fields to translate
    translatable_fields = [
        'title',
        'target_group',
        'eligibility',
        'benefits',
        'documents_required',
        'application_process'
    ]
    
    for field in translatable_fields:
        if field in schema and schema[field]:
            try:
                translated_schema[field] = translate_text(
                    schema[field],
                    target_lang,
                    source_lang
                )
            except Exception as e:
                logger.error(f"Failed to translate field {field}: {e}")
                # Keep original value on error
                translated_schema[field] = schema[field]
    
    return translated_schema
