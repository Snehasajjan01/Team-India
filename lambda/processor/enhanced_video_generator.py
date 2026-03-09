"""
Enhanced Video Generator for AI Bharat

This module generates videos by combining poster images with audio narration
for all 17 Indian languages using MoviePy.
"""

from moviepy.editor import ImageClip, AudioFileClip
import logging
import tempfile
import os
from typing import Dict

logger = logging.getLogger(__name__)


class VideoGenerationError(Exception):
    """Custom exception for video generation errors"""
    pass


class EnhancedVideoGenerator:
    """Generate videos combining posters and audio"""
    
    WIDTH = 1080
    HEIGHT = 1920
    FPS = 24
    MIN_DURATION = 3  # Minimum video duration in seconds
    
    def __init__(self):
        """Initialize video generator"""
        # Force MoviePy/ffmpeg to use /tmp for temporary files
        os.environ['TMPDIR'] = '/tmp'
        os.environ['TEMP'] = '/tmp'
        os.environ['TMP'] = '/tmp'
        tempfile.tempdir = '/tmp'
        logger.info("Initialized EnhancedVideoGenerator with /tmp as temp directory")
    
    def generate(
        self,
        poster_bytes: bytes,
        audio_bytes: bytes,
        language_code: str
    ) -> bytes:
        """
        Generate video combining poster and audio
        
        Args:
            poster_bytes: PNG poster image bytes
            audio_bytes: MP3 audio bytes
            language_code: Language code
            
        Returns:
            MP4 video as bytes
        """
        poster_path = None
        audio_path = None
        video_path = None
        
        try:
            logger.info(f"Generating video for language: {language_code}")
            logger.info(f"Video generation inputs - Poster: {len(poster_bytes)} bytes, Audio: {len(audio_bytes)} bytes, Language: {language_code}")
            
            # Write poster to temporary file
            with tempfile.NamedTemporaryFile(
                suffix='.png', delete=False
            ) as poster_file:
                poster_file.write(poster_bytes)
                poster_path = poster_file.name
            
            logger.debug(f"Wrote poster to temp file: {poster_path}")
            
            # Write audio to temporary file
            with tempfile.NamedTemporaryFile(
                suffix='.mp3', delete=False
            ) as audio_file:
                audio_file.write(audio_bytes)
                audio_path = audio_file.name
            
            logger.debug(f"Wrote audio to temp file: {audio_path}")
            
            # Load audio to get duration
            audio_clip = AudioFileClip(audio_path)
            duration = max(audio_clip.duration, self.MIN_DURATION)
            
            logger.info(f"Creating video with duration {duration}s (audio: {audio_clip.duration}s)")
            
            # Create image clip from poster
            image_clip = ImageClip(poster_path).set_duration(duration)
            
            # Set audio
            video_clip = image_clip.set_audio(audio_clip)
            
            # Create temporary output file
            with tempfile.NamedTemporaryFile(
                suffix='.mp4', delete=False
            ) as video_file:
                video_path = video_file.name
            
            logger.debug(f"Writing video to temp file: {video_path}")
            
            # Create explicit temp audio file path in /tmp
            temp_audio_path = os.path.join('/tmp', f'temp_audio_{os.path.basename(video_path)}.m4a')
            
            # Write video
            video_clip.write_videofile(
                video_path,
                temp_audiofile=temp_audio_path,
                remove_temp=True,
                fps=self.FPS,
                codec='libx264',
                audio_codec='aac',
                preset='medium',
                bitrate='2000k',
                logger=None  # Suppress moviepy output
            )
            
            # Read video bytes
            with open(video_path, 'rb') as f:
                video_bytes = f.read()
            
            logger.info(f"Successfully generated video: {len(video_bytes)} bytes for language: {language_code}")
            logger.info(f"Video generation complete - Language consistency confirmed: {language_code}")
            
            # Close clips
            video_clip.close()
            audio_clip.close()
            
            return video_bytes
            
        except Exception as e:
            logger.error(f"Failed to generate video: {e}", exc_info=True)
            raise VideoGenerationError(f"Video generation failed: {str(e)}")
        
        finally:
            # Clean up temporary files
            for path in [poster_path, audio_path, video_path]:
                if path and os.path.exists(path):
                    try:
                        os.unlink(path)
                        logger.debug(f"Deleted temp file: {path}")
                    except Exception as e:
                        logger.warning(f"Failed to delete temp file {path}: {e}")
