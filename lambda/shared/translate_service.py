"""
AWS Translate Service for AI Bharat

This module provides translation functionality using AWS Translate with support for
all 17 Indian languages, caching, and robust error handling.
"""

import boto3
import logging
import time
from typing import Dict, Optional
from botocore.exceptions import ClientError
from language_config import LanguageRegistry

logger = logging.getLogger(__name__)


class TranslationError(Exception):
    """Custom exception for translation errors"""
    pass


class TranslateService:
    """AWS Translate-based translation service"""
    
    def __init__(self, region: str = "us-east-1"):
        """
        Initialize Translate service
        
        Args:
            region: AWS region for Translate client
        """
        self.translate_client = boto3.client('translate', region_name=region)
        self.language_registry = LanguageRegistry()
        self.cache: Dict[str, str] = {}  # Simple in-memory cache
        logger.info(f"Initialized TranslateService in region {region}")
    
    def translate_text(
        self,
        text: str,
        target_language_code: str,
        source_language_code: str = "en",
        max_retries: int = 3
    ) -> str:
        """
        Translate text using AWS Translate
        
        Args:
            text: Text to translate
            target_language_code: Target language code
            source_language_code: Source language code
            max_retries: Maximum retry attempts
            
        Returns:
            Translated text
            
        Raises:
            TranslationError: If translation fails critically
        """
        if not text or not text.strip():
            return ""
        
        cleaned_text = " ".join(text.split()).strip()
        
        # Check if source and target are the same
        if source_language_code == target_language_code:
            logger.info(f"Source and target language are the same ({source_language_code}), returning original text")
            return cleaned_text
        
        # Get language configurations
        target_lang = self.language_registry.get(target_language_code)
        if not target_lang:
            logger.warning(f"Unsupported target language: {target_language_code}")
            return cleaned_text
        
        # Use translate code (may be fallback for unsupported languages)
        aws_target_code = target_lang.translate_code
        
        # Check cache
        cache_key = f"{source_language_code}:{aws_target_code}:{hash(cleaned_text)}"
        if cache_key in self.cache:
            logger.info(f"Using cached translation for {target_language_code}")
            return self.cache[cache_key]
        
        # AWS Translate has a 10,000 character limit per request
        if len(cleaned_text) > 10000:
            logger.warning(f"Text truncated from {len(cleaned_text)} to 10000 characters")
            cleaned_text = cleaned_text[:10000]
        
        # Retry logic with exponential backoff
        for attempt in range(max_retries):
            try:
                logger.info(
                    f"Translating text from {source_language_code} to {target_language_code} "
                    f"(AWS: {aws_target_code}), attempt {attempt + 1}/{max_retries}"
                )
                
                response = self.translate_client.translate_text(
                    Text=cleaned_text,
                    SourceLanguageCode=source_language_code,
                    TargetLanguageCode=aws_target_code,
                    Settings={
                        'Formality': 'FORMAL'  # Use formal language for government content
                    }
                )
                
                translated_text = response['TranslatedText']
                
                # UTF-8 validation and logging
                logger.info(f"Translated text length: {len(translated_text)} chars")
                logger.debug(f"First 100 chars: {translated_text[:100]}")
                
                # Verify UTF-8 encoding is preserved
                try:
                    # Test that the text can be encoded/decoded as UTF-8
                    utf8_bytes = translated_text.encode('utf-8')
                    decoded_text = utf8_bytes.decode('utf-8')
                    if decoded_text != translated_text:
                        logger.warning("UTF-8 round-trip encoding mismatch detected")
                    else:
                        logger.debug("UTF-8 encoding validation passed")
                except UnicodeEncodeError as e:
                    logger.error(f"UTF-8 encoding validation failed: {e}")
                    # Continue with the text anyway, as AWS Translate should return valid UTF-8
                
                # Cache the result
                self.cache[cache_key] = translated_text
                
                logger.info(
                    f"Successfully translated text from {source_language_code} to "
                    f"{target_language_code} (AWS: {aws_target_code})"
                )
                return translated_text
                
            except ClientError as e:
                error_code = e.response['Error']['Code']
                error_message = e.response['Error']['Message']
                logger.warning(
                    f"Translation attempt {attempt + 1} failed: "
                    f"{error_code} - {error_message}"
                )
                
                # Retry with exponential backoff
                if attempt < max_retries - 1:
                    sleep_time = 2 ** attempt  # 1s, 2s, 4s
                    logger.info(f"Retrying in {sleep_time} seconds...")
                    time.sleep(sleep_time)
                else:
                    logger.error(f"Translation failed after {max_retries} attempts, returning original text")
                    # Return original text instead of raising error
                    return cleaned_text
            except Exception as e:
                logger.error(f"Unexpected error in translation: {e}", exc_info=True)
                # Return original text for unexpected errors
                return cleaned_text
        
        return cleaned_text
    
    def translate_batch(
        self,
        texts: list,
        target_language_code: str,
        source_language_code: str = "en"
    ) -> list:
        """
        Translate multiple texts efficiently
        
        Args:
            texts: List of texts to translate
            target_language_code: Target language code
            source_language_code: Source language code
            
        Returns:
            List of translated texts
        """
        logger.info(f"Translating batch of {len(texts)} texts to {target_language_code}")
        
        # AWS Translate doesn't have native batch API, so we translate individually
        # but with optimized caching
        translated_texts = []
        for text in texts:
            translated = self.translate_text(text, target_language_code, source_language_code)
            translated_texts.append(translated)
        
        return translated_texts
    
    def translate_scheme(
        self,
        scheme: Dict,
        target_language_code: str,
        source_language_code: str = "en"
    ) -> Dict:
        """
        Translate all text fields in scheme dictionary
        
        Args:
            scheme: Scheme data dictionary
            target_language_code: Target language code
            source_language_code: Source language code
            
        Returns:
            Scheme with translated fields
        """
        logger.info(f"Translating scheme to {target_language_code}")
        
        translated_scheme = scheme.copy()
        
        # Fields to translate
        translatable_fields = [
            'scheme_name', 'description', 'eligibility',
            'how_to_apply', 'benefits', 'target_group',
            'documents_required', 'application_process'
        ]
        
        for field in translatable_fields:
            if field in scheme and scheme[field]:
                if isinstance(scheme[field], str):
                    translated_scheme[field] = self.translate_text(
                        scheme[field],
                        target_language_code,
                        source_language_code
                    )
                elif isinstance(scheme[field], list):
                    translated_scheme[field] = self.translate_batch(
                        scheme[field],
                        target_language_code,
                        source_language_code
                    )
        
        # Add language metadata
        translated_scheme['language'] = target_language_code
        
        logger.info(f"Successfully translated scheme to {target_language_code}")
        return translated_scheme
    
    def clear_cache(self):
        """Clear the translation cache"""
        cache_size = len(self.cache)
        self.cache.clear()
        logger.info(f"Cleared translation cache ({cache_size} entries)")
    
    def get_cache_size(self) -> int:
        """Get the number of cached translations"""
        return len(self.cache)
