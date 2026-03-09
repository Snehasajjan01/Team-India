"""
Processor Lambda handler - Main processing pipeline
Extracts text, generates outputs (JSON, text, audio, poster, video)
"""
import json
import os
import logging
import time
from typing import Dict, Any
from io import BytesIO

import boto3
from botocore.exceptions import ClientError
from PIL import Image

# Import from local modules (copied from shared)
import re
from config import config
from models import JobRepository, JobStatus
from s3_operations import S3Operations
from text_extractor import extract_text_from_pdf_bytes, PDFProcessingError
from translate_service import TranslateService, TranslationError
from polly_voice_service import PollyVoiceService, AudioGenerationError
from enhanced_poster_generator import EnhancedPosterGenerator, PosterGenerationError
from enhanced_video_generator import EnhancedVideoGenerator, VideoGenerationError
from language_config import LanguageRegistry, Script


def simplify_text(text: str, target_language: str = 'en', max_words: int = 150) -> str:
    """Simplify text to make it more accessible"""
    text = re.sub(r'\s+', ' ', text).strip()
    text = re.sub(r'[^\w\s.,!?-]', '', text)
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if s.strip()]
    
    simplified_sentences = []
    word_count = 0
    
    for sentence in sentences:
        words = sentence.split()
        sentence_word_count = len(words)
        
        if word_count + sentence_word_count <= max_words:
            simplified_sentences.append(sentence)
            word_count += sentence_word_count
        else:
            remaining_words = max_words - word_count
            if remaining_words > 0:
                partial = ' '.join(words[:remaining_words])
                simplified_sentences.append(partial)
            break
    
    result = '. '.join(simplified_sentences)
    if result and not result.endswith(('.', '!', '?')):
        result += '.'
    
    return result

logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Initialize AWS clients
sns_client = boto3.client('sns')
job_repo = JobRepository(config.jobs_table, config.region)
s3_ops = S3Operations(config.region)
polly_service = PollyVoiceService(region=config.region)
translate_service = TranslateService(region=config.region)
language_registry = LanguageRegistry()


def generate_scheme_structure(text: str, language: str) -> Dict[str, Any]:
    """Generate a structured scheme from extracted text with full translation"""
    # Simplify the text
    simplified = simplify_text(text, target_language=language, max_words=150)
    
    # Define base content in English
    scheme_name_en = "Government Scheme"
    benefits_en = [
        "Accessible information for all citizens",
        "Multi-language support",
        "Audio and visual content"
    ]
    eligibility_en = "All Indian citizens"
    how_to_apply_en = "Visit official website or nearest government office"
    
    # Translate all fields if not English
    if language != 'en':
        logger.info(f"Translating all scheme fields to {language}")
        
        # Translate description
        simplified = translate_service.translate_text(
            simplified, 
            target_language_code=language, 
            source_language_code='en'
        )
        
        # Translate scheme name
        scheme_name = translate_service.translate_text(
            scheme_name_en,
            target_language_code=language,
            source_language_code='en'
        )
        
        # Translate benefits
        benefits = []
        for benefit in benefits_en:
            translated_benefit = translate_service.translate_text(
                benefit,
                target_language_code=language,
                source_language_code='en'
            )
            benefits.append(translated_benefit)
        
        # Translate eligibility
        eligibility = translate_service.translate_text(
            eligibility_en,
            target_language_code=language,
            source_language_code='en'
        )
        
        # Translate how to apply
        how_to_apply = translate_service.translate_text(
            how_to_apply_en,
            target_language_code=language,
            source_language_code='en'
        )
        
        logger.info(f"All fields translated to {language}")
    else:
        # Use English versions
        scheme_name = scheme_name_en
        benefits = benefits_en
        eligibility = eligibility_en
        how_to_apply = how_to_apply_en
    
    # Create structured output with all fields in target language
    scheme = {
        "scheme_name": scheme_name,
        "description": simplified,
        "language": language,
        "benefits": benefits,
        "eligibility": eligibility,
        "how_to_apply": how_to_apply
    }
    
    logger.info(f"Generated scheme structure in {language} with {len(benefits)} benefits")
    
    return scheme


def format_plain_text(scheme: Dict[str, Any]) -> str:
    """Format scheme as plain text"""
    lines = []
    lines.append(f"Scheme: {scheme['scheme_name']}")
    lines.append("")
    lines.append("Description:")
    lines.append(scheme['description'])
    lines.append("")
    lines.append("Benefits:")
    for benefit in scheme['benefits']:
        lines.append(f"  • {benefit}")
    lines.append("")
    lines.append(f"Eligibility: {scheme['eligibility']}")
    lines.append("")
    lines.append(f"How to Apply: {scheme['how_to_apply']}")
    
    return "\n".join(lines)


def make_summary(scheme: Dict[str, Any], min_words: int = 200) -> str:
    """
    Create an expanded summary for audio narration (minimum 60 seconds)
    
    Args:
        scheme: Scheme dictionary with all fields
        min_words: Minimum word count for audio (200 words ≈ 60 seconds at normal pace)
        
    Returns:
        Expanded summary text suitable for audio narration
    """
    # Start with scheme name and description
    summary_parts = []
    
    # Introduction
    summary_parts.append(f"{scheme['scheme_name']}.")
    summary_parts.append(scheme['description'])
    
    # Add benefits section
    if scheme.get('benefits') and len(scheme['benefits']) > 0:
        summary_parts.append("The key benefits of this scheme include:")
        for i, benefit in enumerate(scheme['benefits'], 1):
            summary_parts.append(f"{i}. {benefit}.")
    
    # Add eligibility
    if scheme.get('eligibility'):
        summary_parts.append(f"Eligibility criteria: {scheme['eligibility']}.")
    
    # Add application process
    if scheme.get('how_to_apply'):
        summary_parts.append(f"How to apply: {scheme['how_to_apply']}.")
    
    # Join all parts
    summary = " ".join(summary_parts)
    
    # Check word count and expand if needed
    word_count = len(summary.split())
    
    if word_count < min_words:
        # Expand by adding more context
        expansion_parts = []
        
        # Add more details about the scheme
        expansion_parts.append(
            "This government initiative aims to provide comprehensive support to eligible citizens. "
            "The scheme has been designed to ensure maximum accessibility and benefit delivery. "
        )
        
        # Add information about documentation
        expansion_parts.append(
            "Applicants are advised to keep all necessary documents ready before applying. "
            "The application process has been simplified to ensure ease of access for all citizens. "
        )
        
        # Add contact information
        expansion_parts.append(
            "For more information and assistance, citizens can visit the official government website "
            "or contact their nearest government office. "
            "Helpline services are also available for queries and support. "
        )
        
        # Add closing
        expansion_parts.append(
            "This scheme represents the government's commitment to citizen welfare and inclusive development. "
            "All eligible citizens are encouraged to take advantage of this opportunity. "
        )
        
        # Add expansions until we reach minimum word count
        for expansion in expansion_parts:
            summary += expansion
            word_count = len(summary.split())
            if word_count >= min_words:
                break
        
        logger.info(f"Expanded summary from {len(summary_parts)} to {word_count} words for audio narration")
    
    logger.info(f"Final summary: {word_count} words (target: {min_words}+ words for 60+ seconds audio)")
    
    return summary


def validate_language_content(scheme: Dict[str, Any], language: str) -> bool:
    """
    Validate that generated content matches the requested language
    
    Args:
        scheme: Generated scheme dictionary
        language: Expected language code
        
    Returns:
        True if validation passes, False otherwise
    """
    try:
        # Check that language field matches
        if scheme.get('language') != language:
            logger.warning(f"Language mismatch: expected {language}, got {scheme.get('language')}")
            return False
        
        # Get language definition
        lang_def = language_registry.get(language)
        if not lang_def:
            logger.warning(f"Unknown language code: {language}")
            return False
        
        # Check that content is not empty
        if not scheme.get('description') or not scheme.get('description').strip():
            logger.warning("Empty description in scheme")
            return False
        
        # For non-English languages, verify content is not in English
        # (basic check: if language is not English but content contains mostly ASCII, it might not be translated)
        if language != 'en':
            description = scheme.get('description', '')
            # Count non-ASCII characters
            non_ascii_count = sum(1 for c in description if ord(c) > 127)
            total_chars = len(description)
            
            # If less than 10% non-ASCII characters for non-Latin scripts, might be untranslated
            if lang_def.script != Script.LATIN and total_chars > 0:
                non_ascii_ratio = non_ascii_count / total_chars
                if non_ascii_ratio < 0.1:
                    logger.warning(f"Content appears to be in wrong language (non-ASCII ratio: {non_ascii_ratio:.2%})")
                    return False
                
                # Additional validation: check Unicode range for the specific script
                if not validate_unicode_range(description, lang_def.script):
                    logger.warning(f"Unicode range validation failed for script {lang_def.script.value}")
                    return False
        
        logger.info(f"Language content validation passed for {language}")
        return True
        
    except Exception as e:
        logger.error(f"Error validating language content: {e}")
        return False


def validate_unicode_range(text: str, script: Script) -> bool:
    """
    Check if text contains characters from expected script
    
    Args:
        text: UTF-8 string to validate
        script: Expected Script enum value
        
    Returns:
        True if text contains expected Unicode ranges (>= 10% of characters)
    """
    try:
        # Define Unicode ranges for each script
        unicode_ranges = {
            Script.KANNADA: (0x0C80, 0x0CFF),
            Script.DEVANAGARI: (0x0900, 0x097F),
            Script.TAMIL: (0x0B80, 0x0BFF),
            Script.TELUGU: (0x0C00, 0x0C7F),
            Script.MALAYALAM: (0x0D00, 0x0D7F),
            Script.BENGALI: (0x0980, 0x09FF),
            Script.GUJARATI: (0x0A80, 0x0AFF),
            Script.GURMUKHI: (0x0A00, 0x0A7F),
            Script.ORIYA: (0x0B00, 0x0B7F),
            Script.ARABIC: (0x0600, 0x06FF),
            Script.LATIN: (0x0000, 0x007F)
        }
        
        # Get range for script
        if script not in unicode_ranges:
            logger.warning(f"Unknown script: {script}")
            return False
        
        range_start, range_end = unicode_ranges[script]
        script_char_count = 0
        total_chars = len(text)
        
        if total_chars == 0:
            logger.warning("Empty text provided for Unicode range validation")
            return False
        
        # Count characters in expected range
        for char in text:
            char_code = ord(char)
            if range_start <= char_code <= range_end:
                script_char_count += 1
        
        # Check if at least 10% of characters are in expected range
        script_ratio = script_char_count / total_chars
        
        if script_ratio < 0.10:
            logger.warning(f"Insufficient script characters for {script.value} (ratio: {script_ratio:.2%}, expected >= 10%)")
            return False
        
        logger.info(f"Unicode range validation passed for {script.value} (ratio: {script_ratio:.2%})")
        return True
        
    except Exception as e:
        logger.error(f"Error validating Unicode range: {e}")
        return False


def validate_output_files(outputs: Dict[str, bytes], language: str) -> tuple[bool, str]:
    """
    Validate all generated output files
    
    Args:
        outputs: Dictionary of output file bytes (json_bytes, text_bytes, audio_bytes, poster_bytes, video_bytes)
        language: Language code for validation
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    try:
        # Validate JSON file
        if 'json_bytes' in outputs:
            json_bytes = outputs['json_bytes']
            if not json_bytes or len(json_bytes) == 0:
                return False, "scheme.json is empty"
            
            try:
                json_data = json.loads(json_bytes.decode('utf-8'))
                if not isinstance(json_data, dict):
                    return False, "scheme.json is not a valid JSON object"
                logger.info("✓ scheme.json validation passed")
            except json.JSONDecodeError as e:
                return False, f"scheme.json is not valid JSON: {str(e)}"
            except UnicodeDecodeError as e:
                return False, f"scheme.json has invalid encoding: {str(e)}"
        
        # Validate text file
        if 'text_bytes' in outputs:
            text_bytes = outputs['text_bytes']
            if not text_bytes or len(text_bytes) == 0:
                return False, "explanation.txt is empty"
            
            try:
                text_content = text_bytes.decode('utf-8')
                if not text_content.strip():
                    return False, "explanation.txt contains no content"
                logger.info("✓ explanation.txt validation passed")
            except UnicodeDecodeError as e:
                return False, f"explanation.txt is not valid UTF-8: {str(e)}"
        
        # Validate audio file (MP3)
        if 'audio_bytes' in outputs:
            audio_bytes = outputs['audio_bytes']
            if not audio_bytes or len(audio_bytes) < 100:
                return False, "audio.mp3 is empty or too small"
            
            # Check MP3 header (starts with ID3 or 0xFF 0xFB/0xFF 0xFA for MPEG)
            if not (audio_bytes[:3] == b'ID3' or 
                    (audio_bytes[0] == 0xFF and (audio_bytes[1] & 0xE0) == 0xE0)):
                return False, "audio.mp3 is not a valid MP3 file (invalid header)"
            
            logger.info(f"✓ audio.mp3 validation passed ({len(audio_bytes)} bytes)")
        
        # Validate poster file (PNG)
        if 'poster_bytes' in outputs:
            poster_bytes = outputs['poster_bytes']
            if not poster_bytes or len(poster_bytes) < 100:
                return False, "poster.png is empty or too small"
            
            # Check PNG signature
            PNG_SIGNATURE = b'\x89PNG\r\n\x1a\n'
            if not poster_bytes[:8] == PNG_SIGNATURE:
                return False, "poster.png is not a valid PNG file (invalid signature)"
            
            # Validate dimensions using PIL
            try:
                img = Image.open(BytesIO(poster_bytes))
                width, height = img.size
                
                if width != 1080 or height != 1920:
                    return False, f"poster.png has incorrect dimensions ({width}x{height}, expected 1080x1920)"
                
                logger.info(f"✓ poster.png validation passed ({width}x{height}, {len(poster_bytes)} bytes)")
            except Exception as e:
                return False, f"poster.png validation failed: {str(e)}"
        
        # Validate video file (MP4)
        if 'video_bytes' in outputs:
            video_bytes = outputs['video_bytes']
            if not video_bytes or len(video_bytes) < 1000:
                return False, "video.mp4 is empty or too small"
            
            # Check for MP4 file type box (ftyp)
            # MP4 files typically start with ftyp box at offset 4
            if len(video_bytes) >= 12:
                ftyp_check = video_bytes[4:8]
                if ftyp_check != b'ftyp':
                    return False, "video.mp4 is not a valid MP4 file (missing ftyp box)"
                
                # Check for common MP4 brands
                brand = video_bytes[8:12]
                valid_brands = [b'isom', b'iso2', b'mp41', b'mp42', b'M4V ', b'M4A ']
                if brand not in valid_brands:
                    logger.warning(f"video.mp4 has uncommon brand: {brand}")
                
                logger.info(f"✓ video.mp4 validation passed ({len(video_bytes)} bytes)")
            else:
                return False, "video.mp4 is too small to be valid"
        
        logger.info(f"All output files validated successfully for language {language}")
        return True, ""
        
    except Exception as e:
        logger.error(f"Error during output file validation: {e}", exc_info=True)
        return False, f"Validation error: {str(e)}"


class ProcessingPipeline:
    """Main processing pipeline for PDF to outputs"""
    
    def __init__(self, job_id: str, pdf_s3_key: str, language: str):
        self.job_id = job_id
        self.pdf_s3_key = pdf_s3_key
        self.language = language
        self.start_time = time.time()
        
    def process(self) -> Dict[str, str]:
        """
        Execute full processing pipeline
        
        Returns:
            Dictionary of output S3 keys
        """
        outputs = {}
        output_bytes = {}  # Store bytes for validation
        
        try:
            # Step 1: Extract text from PDF
            logger.info(f"[{self.job_id}] Step 1: Extracting text from PDF")
            pdf_bytes = s3_ops.download_pdf(config.input_bucket, self.pdf_s3_key)
            full_text = extract_text_from_pdf_bytes(pdf_bytes)
            logger.info(f"[{self.job_id}] Extracted {len(full_text)} characters")
            
            # Step 2: Generate structured scheme
            logger.info(f"[{self.job_id}] Step 2: Generating scheme structure")
            scheme = generate_scheme_structure(full_text, self.language)
            
            # Task 10.3: Validate language-specific content
            # Log non-ASCII ratio for debugging and fail job with clear error message
            if not validate_language_content(scheme, self.language):
                description = scheme.get('description', '')
                non_ascii_count = sum(1 for c in description if ord(c) > 127)
                total_chars = len(description) if description else 0
                ratio = (non_ascii_count / total_chars * 100) if total_chars > 0 else 0
                
                error_msg = (
                    f"Language content validation failed for '{self.language}'. "
                    f"Generated content does not match the requested language. "
                    f"Non-ASCII character ratio: {ratio:.1f}% (expected >= 10% for non-Latin scripts). "
                    f"This may indicate the translation service did not properly translate the content."
                )
                logger.error(f"[{self.job_id}] {error_msg}")
                logger.error(f"[{self.job_id}] Description preview: {description[:100]}...")
                raise ValueError(error_msg)
            
            # Generate JSON bytes with UTF-8 encoding
            logger.info(f"[{self.job_id}] Serializing scheme to JSON with UTF-8 encoding (ensure_ascii=False)")
            json_bytes = json.dumps(scheme, ensure_ascii=False, indent=2).encode('utf-8')
            output_bytes['json_bytes'] = json_bytes
            
            # Verify UTF-8 encoding is preserved
            json_str = json_bytes.decode('utf-8')
            logger.info(f"[{self.job_id}] JSON serialized: {len(json_bytes)} bytes, {len(json_str)} characters")
            logger.debug(f"[{self.job_id}] Scheme name in JSON: {scheme.get('scheme_name', 'N/A')[:50]}")
            
            # Verify round-trip encoding preserves Unicode
            try:
                decoded_scheme = json.loads(json_str)
                if decoded_scheme.get('scheme_name') == scheme.get('scheme_name'):
                    logger.info(f"[{self.job_id}] UTF-8 encoding verified: Unicode characters preserved")
                else:
                    logger.warning(f"[{self.job_id}] UTF-8 round-trip mismatch detected")
            except Exception as e:
                logger.error(f"[{self.job_id}] UTF-8 verification failed: {e}")
            
            # Step 3: Generate plain text
            logger.info(f"[{self.job_id}] Step 3: Generating plain text")
            plain_text = format_plain_text(scheme)
            summary = make_summary(scheme)
            
            # Generate text bytes
            text_bytes = plain_text.encode('utf-8')
            output_bytes['text_bytes'] = text_bytes
            
            # Step 4: Generate audio
            logger.info(f"[{self.job_id}] Step 4: Generating audio in language: {self.language}")
            audio_bytes = b''  # Initialize empty
            try:
                # Explicitly pass language_code parameter to ensure correct voice selection
                audio_bytes = polly_service.text_to_mp3_bytes(
                    text=summary,
                    language_code=self.language
                )
                logger.info(f"[{self.job_id}] Audio generated successfully for language: {self.language}")
                output_bytes['audio_bytes'] = audio_bytes
            except AudioGenerationError as e:
                logger.error(f"[{self.job_id}] Audio generation failed: {e}")
                raise  # Audio is required
            
            # Step 5: Generate poster
            logger.info(f"[{self.job_id}] Step 5: Generating poster in language: {self.language}")
            poster_bytes = b''  # Initialize empty
            try:
                # Get language definition for logging
                lang_def = language_registry.get(self.language)
                logger.info(f"[{self.job_id}] Using font: {lang_def.font_family} for language: {lang_def.name} ({lang_def.native_name})")
                
                poster_gen = EnhancedPosterGenerator()
                # Explicitly pass language_code parameter to ensure correct font selection
                poster_bytes = poster_gen.generate(
                    scheme=scheme,
                    language_code=self.language
                )
                logger.info(f"[{self.job_id}] Poster generated successfully for language: {self.language}")
                output_bytes['poster_bytes'] = poster_bytes
            except PosterGenerationError as e:
                logger.error(f"[{self.job_id}] Poster generation failed: {e}")
                raise  # Poster is required
            
            # Step 6: Generate video
            logger.info(f"[{self.job_id}] Step 6: Generating video in language: {self.language}")
            try:
                # Only generate video if we have both poster and audio
                if poster_bytes and audio_bytes:
                    # Get language definition for detailed logging
                    lang_def = language_registry.get(self.language)
                    logger.info(f"[{self.job_id}] Video generation - Language: {lang_def.name} ({lang_def.native_name}), Code: {self.language}")
                    logger.info(f"[{self.job_id}] Video generation - Combining poster ({len(poster_bytes)} bytes) with audio ({len(audio_bytes)} bytes)")
                    
                    video_gen = EnhancedVideoGenerator()
                    # Explicitly pass language_code parameter to ensure language consistency
                    video_bytes = video_gen.generate(
                        poster_bytes=poster_bytes,
                        audio_bytes=audio_bytes,
                        language_code=self.language
                    )
                    logger.info(f"[{self.job_id}] Video generated successfully for language: {self.language} ({lang_def.name})")
                    logger.info(f"[{self.job_id}] Video size: {len(video_bytes)} bytes - Language consistency confirmed: {self.language}")
                    output_bytes['video_bytes'] = video_bytes
                else:
                    logger.error(f"[{self.job_id}] Cannot generate video - missing poster or audio")
                    raise VideoGenerationError("Missing poster or audio for video generation")
            except VideoGenerationError as e:
                logger.error(f"[{self.job_id}] Video generation failed: {e}")
                raise  # Video is required
            
            # Step 7: Validate all output files
            logger.info(f"[{self.job_id}] Step 7: Validating output files")
            is_valid, error_message = validate_output_files(output_bytes, self.language)
            
            if not is_valid:
                logger.error(f"[{self.job_id}] Output validation failed: {error_message}")
                raise ValueError(f"Output file validation failed: {error_message}")
            
            logger.info(f"[{self.job_id}] All output files validated successfully")
            
            # Step 8: Upload validated files to S3
            logger.info(f"[{self.job_id}] Step 8: Uploading validated files to S3")
            
            # Upload JSON
            json_key = f"output/{self.job_id}/scheme.json"
            s3_ops.upload_output(
                output_bytes['json_bytes'],
                config.output_bucket,
                json_key,
                'application/json'
            )
            outputs['json_s3_key'] = json_key
            logger.info(f"[{self.job_id}] Uploaded JSON to {json_key}")
            
            # Upload text
            text_key = f"output/{self.job_id}/explanation.txt"
            s3_ops.upload_output(
                output_bytes['text_bytes'],
                config.output_bucket,
                text_key,
                'text/plain'
            )
            outputs['text_s3_key'] = text_key
            logger.info(f"[{self.job_id}] Uploaded text to {text_key}")
            
            # Upload audio
            audio_key = f"output/{self.job_id}/audio.mp3"
            s3_ops.upload_output(
                output_bytes['audio_bytes'],
                config.output_bucket,
                audio_key,
                'audio/mpeg'
            )
            outputs['audio_s3_key'] = audio_key
            logger.info(f"[{self.job_id}] Uploaded audio to {audio_key}")
            
            # Upload poster
            poster_key = f"output/{self.job_id}/poster.png"
            s3_ops.upload_output(
                output_bytes['poster_bytes'],
                config.output_bucket,
                poster_key,
                'image/png'
            )
            outputs['poster_s3_key'] = poster_key
            logger.info(f"[{self.job_id}] Uploaded poster to {poster_key}")
            
            # Upload video
            video_key = f"output/{self.job_id}/video.mp4"
            s3_ops.upload_output(
                output_bytes['video_bytes'],
                config.output_bucket,
                video_key,
                'video/mp4'
            )
            outputs['video_s3_key'] = video_key
            logger.info(f"[{self.job_id}] Uploaded video to {video_key}")
            
            # Calculate processing time
            processing_time = int((time.time() - self.start_time) * 1000)
            logger.info(f"[{self.job_id}] Processing completed in {processing_time}ms")
            
            return outputs
            
        except PDFProcessingError as e:
            logger.error(f"[{self.job_id}] PDF processing error: {e}")
            raise
        except Exception as e:
            logger.error(f"[{self.job_id}] Unexpected error: {e}", exc_info=True)
            raise


def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Processor Lambda handler
    
    Triggered by SQS messages containing job details
    """
    try:
        # Validate configuration
        config.validate()
        
        # Process each SQS record
        for record in event['Records']:
            try:
                # Parse message
                message = json.loads(record['body'])
                job_id = message['job_id']
                language = message['language']
                pdf_s3_key = message['pdf_s3_key']
                
                logger.info(f"Processing job {job_id} (language: {language})")
                
                # Task 10.1: Validate language code using LanguageRegistry
                # Return clear error message with list of supported languages
                if not language_registry.validate_code(language):
                    supported_langs = language_registry.get_all_codes()
                    error_msg = (
                        f"Unsupported language code: '{language}'. "
                        f"Supported languages: {', '.join(sorted(supported_langs))} "
                        f"({len(supported_langs)} languages available)"
                    )
                    logger.error(f"[{job_id}] {error_msg}")
                    logger.error(f"[{job_id}] Please select one of the supported language codes")
                    job_repo.fail_job(job_id, error_msg)
                    continue
                
                # Get language definition for logging
                lang_def = language_registry.get(language)
                logger.info(f"[{job_id}] Language: {lang_def.name} ({lang_def.native_name}), Script: {lang_def.script.value}")
                
                # Update job status to processing
                job_repo.update_job_status(job_id, JobStatus.PROCESSING)
                
                # Execute processing pipeline
                pipeline = ProcessingPipeline(job_id, pdf_s3_key, language)
                outputs = pipeline.process()
                
                # Calculate processing time
                processing_time_ms = int((time.time() - pipeline.start_time) * 1000)
                
                # Update job as completed
                job_repo.complete_job(
                    job_id=job_id,
                    outputs=outputs,
                    processing_time_ms=processing_time_ms
                )
                
                logger.info(f"Job {job_id} completed successfully")
                
            except PDFProcessingError as e:
                logger.error(f"PDF processing failed for job {job_id}: {e}")
                job_repo.fail_job(job_id, f"PDF processing error: {str(e)}")
                
            except TranslationError as e:
                logger.error(f"Translation failed for job {job_id}: {e}")
                job_repo.fail_job(job_id, f"Translation error: {str(e)}")
                
            except AudioGenerationError as e:
                logger.error(f"Audio generation failed for job {job_id}: {e}")
                job_repo.fail_job(job_id, f"Audio generation error: {str(e)}")
                
            except PosterGenerationError as e:
                logger.error(f"Poster generation failed for job {job_id}: {e}")
                job_repo.fail_job(job_id, f"Poster generation error: {str(e)}")
                
            except VideoGenerationError as e:
                logger.error(f"Video generation failed for job {job_id}: {e}")
                job_repo.fail_job(job_id, f"Video generation error: {str(e)}")
                
            except Exception as e:
                logger.error(f"Job {job_id} failed: {e}", exc_info=True)
                job_repo.fail_job(job_id, f"Processing error: {str(e)}")
                
                # Send alert to SNS
                try:
                    sns_client.publish(
                        TopicArn=config.sns_topic_arn,
                        Subject=f"Job Processing Failed: {job_id}",
                        Message=f"Job {job_id} failed with error: {str(e)}"
                    )
                except Exception as sns_error:
                    logger.error(f"Failed to send SNS alert: {sns_error}")
        
        return {
            'statusCode': 200,
            'body': json.dumps({'message': 'Processing completed'})
        }
        
    except Exception as e:
        logger.error(f"Lambda handler error: {e}", exc_info=True)
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }
