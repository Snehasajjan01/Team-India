"""
AWS Polly Voice Service for AI Bharat

This module provides text-to-speech functionality using AWS Polly with support for
all 17 Indian languages, neural voices, and robust error handling.
"""

import boto3
import logging
import time
from typing import Optional
from botocore.exceptions import ClientError
from language_config import LanguageRegistry

logger = logging.getLogger(__name__)


class AudioGenerationError(Exception):
    """Custom exception for audio generation errors"""
    pass


class PollyVoiceService:
    """AWS Polly-based text-to-speech service"""
    
    def __init__(self, region: str = "us-east-1"):
        """
        Initialize Polly voice service
        
        Args:
            region: AWS region for Polly client
        """
        self.polly_client = boto3.client('polly', region_name=region)
        self.language_registry = LanguageRegistry()
        logger.info(f"Initialized PollyVoiceService in region {region}")
    
    def text_to_mp3_bytes(
        self,
        text: str,
        language_code: str,
        max_retries: int = 3
    ) -> bytes:
        """
        Convert text to MP3 audio using AWS Polly
        
        Args:
            text: Text to convert to speech
            language_code: Language code (en, hi, ta, etc.)
            max_retries: Maximum retry attempts
            
        Returns:
            MP3 audio as bytes
            
        Raises:
            AudioGenerationError: If synthesis fails
        """
        if not text or not text.strip():
            raise AudioGenerationError("No text provided for voice generation")
        
        # Get language configuration
        lang_def = self.language_registry.get(language_code)
        if not lang_def:
            logger.warning(f"Unsupported language {language_code}, defaulting to English")
            lang_def = self.language_registry.get("en")
        
        # Log voice selection from LanguageRegistry
        logger.info(
            f"Language '{language_code}' mapped to Polly voice '{lang_def.polly_voice_id}' "
            f"(engine: {lang_def.polly_engine}) from LanguageRegistry"
        )
        
        # Clean text - remove extra whitespace
        cleaned_text = " ".join(text.split()).strip()
        
        # Truncate if too long (Polly limit: 3000 characters for standard, 6000 for neural)
        max_chars = 6000 if lang_def.polly_engine == "neural" else 3000
        if len(cleaned_text) > max_chars:
            logger.warning(
                f"Text truncated from {len(cleaned_text)} to {max_chars} characters "
                f"for {language_code}"
            )
            cleaned_text = cleaned_text[:max_chars]
        
        # Retry logic with exponential backoff and engine fallback
        engines_to_try = [lang_def.polly_engine]
        
        # Add fallback to standard engine if neural fails
        if lang_def.polly_engine == 'neural':
            engines_to_try.append('standard')
        
        for engine in engines_to_try:
            for attempt in range(max_retries):
                try:
                    logger.info(
                        f"Synthesizing speech for {language_code} using {lang_def.polly_voice_id} "
                        f"({engine} engine, LanguageCode: {lang_def.polly_language_code}), "
                        f"attempt {attempt + 1}/{max_retries}"
                    )
                    
                    response = self.polly_client.synthesize_speech(
                        Text=cleaned_text,
                        OutputFormat='mp3',
                        VoiceId=lang_def.polly_voice_id,
                        Engine=engine,
                        LanguageCode=lang_def.polly_language_code,  # Required for bilingual voices
                        TextType='text',
                        SampleRate='24000'  # High quality audio
                    )
                    
                    # Read audio stream
                    audio_bytes = response['AudioStream'].read()
                    
                    if not audio_bytes:
                        raise AudioGenerationError("Generated audio is empty")
                    
                    logger.info(
                        f"Successfully generated {len(audio_bytes)} bytes of audio "
                        f"for {language_code} using {lang_def.polly_voice_id} ({engine} engine)"
                    )
                    return audio_bytes
                    
                except ClientError as e:
                    error_code = e.response['Error']['Code']
                    error_message = e.response['Error']['Message']
                    
                    # If ValidationException about engine, try fallback immediately
                    if error_code == 'ValidationException' and 'engine' in error_message.lower():
                        logger.warning(
                            f"Engine {engine} not supported for {lang_def.polly_voice_id}, "
                            f"trying fallback..."
                        )
                        break  # Break inner loop to try next engine
                    
                    logger.warning(
                        f"Polly synthesis attempt {attempt + 1} failed: "
                        f"{error_code} - {error_message}"
                    )
                    
                    # Retry with exponential backoff
                    if attempt < max_retries - 1:
                        sleep_time = 2 ** attempt  # 1s, 2s, 4s
                        logger.info(f"Retrying in {sleep_time} seconds...")
                        time.sleep(sleep_time)
                    else:
                        # If this was the last engine to try, raise error
                        if engine == engines_to_try[-1]:
                            raise AudioGenerationError(
                                f"Failed to generate audio after {max_retries} attempts with all engines: "
                                f"{error_code} - {error_message}"
                            )
                except Exception as e:
                    logger.error(f"Unexpected error in audio generation: {e}", exc_info=True)
                    raise AudioGenerationError(f"Audio generation failed: {str(e)}")
        
        raise AudioGenerationError("Audio generation failed after all retries")
    
    def get_available_voices(self, language_code: str) -> list:
        """
        Get all available Polly voices for a language
        
        Args:
            language_code: Language code
            
        Returns:
            List of voice dictionaries
        """
        try:
            response = self.polly_client.describe_voices(
                LanguageCode=language_code
            )
            voices = response.get('Voices', [])
            logger.info(f"Found {len(voices)} voices for language {language_code}")
            return voices
        except ClientError as e:
            logger.error(f"Failed to get voices for {language_code}: {e}")
            return []
    
    def validate_voice(self, voice_id: str) -> bool:
        """
        Check if a voice ID is available
        
        Args:
            voice_id: Polly voice ID
            
        Returns:
            True if voice exists, False otherwise
        """
        try:
            response = self.polly_client.describe_voices()
            voices = response.get('Voices', [])
            return any(voice['Id'] == voice_id for voice in voices)
        except ClientError as e:
            logger.error(f"Failed to validate voice {voice_id}: {e}")
            return False
