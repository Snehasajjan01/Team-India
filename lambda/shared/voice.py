"""
Voice/audio generation module using gTTS

DEPRECATED: This module is deprecated and should not be used for new code.
Use polly_voice_service.PollyVoiceService instead for AWS Polly-based audio generation
with support for 17 Indian languages and neural voices.

This file is kept for backward compatibility only.
"""
import logging
import time
import random
from io import BytesIO
from typing import Optional

try:
    from gtts import gTTS
except ImportError:
    gTTS = None

logger = logging.getLogger(__name__)


class AudioGenerationError(Exception):
    """Custom exception for audio generation errors"""
    pass


def text_to_mp3_bytes(
    text: str,
    lang: str = "en",
    tld: str = "co.in",
    max_retries: int = 3
) -> bytes:
    """
    Convert text to MP3 audio bytes with retry logic
    
    Args:
        text: Text to convert to speech
        lang: Language code (en, hi, kn, te, ta)
        tld: Top-level domain for gTTS (co.in for Indian accent)
        max_retries: Maximum number of retry attempts
        
    Returns:
        MP3 audio as bytes
        
    Raises:
        AudioGenerationError: If audio generation fails after retries
    """
    if not text or not text.strip():
        raise AudioGenerationError("No text provided for voice generation")
    
    if gTTS is None:
        raise AudioGenerationError("gTTS library not available")
    
    # Clean text
    cleaned = " ".join(text.split()).strip()
    
    # Validate language
    valid_langs = ['en', 'hi', 'kn', 'te', 'ta']
    if lang not in valid_langs:
        logger.warning(f"Invalid language {lang}, defaulting to 'en'")
        lang = 'en'
    
    for attempt in range(max_retries):
        try:
            fp = BytesIO()
            tts = gTTS(text=cleaned, lang=lang, tld=tld, slow=False)
            tts.write_to_fp(fp)
            audio_bytes = fp.getvalue()
            
            if not audio_bytes:
                raise AudioGenerationError("Generated audio is empty")
            
            logger.info(f"Generated {len(audio_bytes)} bytes of audio in {lang}")
            return audio_bytes
            
        except Exception as e:
            logger.warning(f"Audio generation attempt {attempt + 1} failed: {e}")
            
            if attempt < max_retries - 1:
                # Exponential backoff with jitter
                delay = min(1.0 * (2 ** attempt), 10.0)
                jitter = delay * 0.1 * (2 * random.random() - 1)
                sleep_time = delay + jitter
                time.sleep(sleep_time)
            else:
                logger.error(f"Audio generation failed after {max_retries} attempts")
                raise AudioGenerationError(
                    f"Failed to generate audio after {max_retries} attempts: {str(e)}"
                )
    
    raise AudioGenerationError("Audio generation failed")


def get_tts_language(language_code: str) -> str:
    """
    Map language code to gTTS language code
    
    Args:
        language_code: Language code (en, hi, kn, te, ta)
        
    Returns:
        gTTS language code
    """
    # gTTS language mapping
    lang_map = {
        'en': 'en',
        'hi': 'hi',
        'kn': 'kn',
        'te': 'te',
        'ta': 'ta'
    }
    
    return lang_map.get(language_code, 'en')
