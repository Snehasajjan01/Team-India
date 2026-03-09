"""
Enhanced Poster Generator for AI Bharat

This module generates multilingual posters with proper Unicode rendering for all 17 Indian languages,
featuring a beige background, announcement header, and megaphone icon.
"""

from PIL import Image, ImageDraw, ImageFont
import logging
from io import BytesIO
from typing import Dict, Tuple, Optional
import os
from language_config import LanguageRegistry

logger = logging.getLogger(__name__)


class PosterGenerationError(Exception):
    """Custom exception for poster generation errors"""
    pass


class EnhancedPosterGenerator:
    """Generate multilingual posters with proper Unicode rendering"""
    
    # Design constants
    WIDTH = 1080
    HEIGHT = 1920
    BACKGROUND_COLOR = (210, 180, 140)  # Beige/cardboard
    TEXT_COLOR = (0, 0, 0)  # Black
    HEADER_COLOR = (255, 140, 0)  # Saffron
    PADDING = 40
    MIN_FONT_SIZE = 24
    
    def __init__(self, font_directory: str = "/opt/fonts"):
        """
        Initialize poster generator
        
        Args:
            font_directory: Path to directory containing Noto Sans fonts
        """
        self.font_directory = font_directory
        self.language_registry = LanguageRegistry()
        self.font_cache: Dict[str, ImageFont.FreeTypeFont] = {}
        logger.info(f"Initialized EnhancedPosterGenerator with font directory: {font_directory}")
    
    def generate(self, scheme: Dict, language_code: str) -> bytes:
        """
        Generate poster and return PNG bytes
        
        Args:
            scheme: Scheme data dictionary
            language_code: Language code
            
        Returns:
            PNG image as bytes
        """
        try:
            logger.info(f"Generating poster for language: {language_code}")
            
            # Create image with beige background
            img = Image.new('RGB', (self.WIDTH, self.HEIGHT), self.BACKGROUND_COLOR)
            draw = ImageDraw.Draw(img)
            
            # Get language configuration
            lang_def = self.language_registry.get(language_code)
            if not lang_def:
                raise PosterGenerationError(f"Unsupported language: {language_code}")
            
            # Load fonts for this language
            title_font = self._load_font(lang_def.font_family, 56)
            header_font = self._load_font(lang_def.font_family, 42)
            body_font = self._load_font(lang_def.font_family, 32)
            small_font = self._load_font(lang_def.font_family, 28)
            
            y_offset = self.PADDING
            
            # Draw "Announcement!" header with megaphone icon
            announcement_text = self._get_announcement_text(language_code)
            y_offset = self._draw_header(
                draw, announcement_text, header_font, y_offset
            )
            
            y_offset += 30
            
            # Draw scheme title
            title = scheme.get('scheme_name', scheme.get('title', 'Government Scheme'))
            y_offset = self._draw_text_block(
                draw, title, title_font, self.HEADER_COLOR,
                y_offset, max_width=self.WIDTH - 2 * self.PADDING,
                align='center', rtl=lang_def.rtl
            )
            
            y_offset += 40
            
            # Draw sections
            sections = [
                (self._get_label('eligibility', language_code), 
                 scheme.get('eligibility', scheme.get('target_group', ''))),
                (self._get_label('benefits', language_code),
                 self._format_list(scheme.get('benefits', []))),
                (self._get_label('how_to_apply', language_code),
                 scheme.get('how_to_apply', scheme.get('application_process', '')))
            ]
            
            for section_title, section_content in sections:
                if not section_content:
                    continue
                
                # Draw section title
                y_offset = self._draw_text_block(
                    draw, section_title, header_font, self.HEADER_COLOR,
                    y_offset, max_width=self.WIDTH - 2 * self.PADDING,
                    rtl=lang_def.rtl
                )
                
                y_offset += 15
                
                # Draw section content
                y_offset = self._draw_text_block(
                    draw, section_content, body_font, self.TEXT_COLOR,
                    y_offset, max_width=self.WIDTH - 2 * self.PADDING - 20,
                    x_offset=self.PADDING + 20, rtl=lang_def.rtl
                )
                
                y_offset += 30
            
            # Draw footer with government awareness message
            footer_text = self._get_footer_text(language_code)
            y_offset = self.HEIGHT - 100
            self._draw_text_block(
                draw, footer_text, small_font, self.TEXT_COLOR,
                y_offset, max_width=self.WIDTH - 2 * self.PADDING,
                align='center', rtl=lang_def.rtl
            )
            
            # Convert to PNG bytes
            poster_bytes = self._image_to_bytes(img)
            logger.info(f"Successfully generated poster: {len(poster_bytes)} bytes")
            return poster_bytes
            
        except Exception as e:
            logger.error(f"Failed to generate poster: {e}", exc_info=True)
            raise PosterGenerationError(f"Poster generation failed: {str(e)}")
    
    def _load_font(self, font_family: str, size: int) -> ImageFont.FreeTypeFont:
        """Load font with caching and validation
        
        Validates font file existence before loading and implements fallback
        to NotoSans-Regular.ttf if language-specific font is missing.
        """
        cache_key = f"{font_family}:{size}"
        
        if cache_key in self.font_cache:
            return self.font_cache[cache_key]
        
        font_path = os.path.join(self.font_directory, font_family)
        
        # Check if font file exists before attempting to load
        if not os.path.exists(font_path):
            logger.error(f"Font file not found: {font_path}")
            logger.error(f"Font directory: {self.font_directory}")
            logger.error(f"Requested font family: {font_family}")
            
            # Attempt fallback to NotoSans-Regular.ttf
            fallback_path = os.path.join(self.font_directory, "NotoSans-Regular.ttf")
            
            if os.path.exists(fallback_path):
                logger.warning(f"Using fallback font: {fallback_path}")
                try:
                    font = ImageFont.truetype(fallback_path, size)
                    self.font_cache[cache_key] = font
                    return font
                except Exception as e:
                    logger.error(f"Failed to load fallback font {fallback_path}: {e}")
                    raise PosterGenerationError(f"Failed to load fallback font: {e}")
            else:
                logger.error(f"Fallback font not found: {fallback_path}")
                raise PosterGenerationError(f"Font file not found: {font_family}")
        
        # Font file exists, attempt to load it
        try:
            font = ImageFont.truetype(font_path, size)
            self.font_cache[cache_key] = font
            logger.info(f"Successfully loaded font: {font_path} at size {size}")
            return font
        except Exception as e:
            logger.error(f"Failed to load font {font_path}: {e}")
            logger.error(f"Error type: {type(e).__name__}")
            logger.error(f"Error details: {str(e)}")
            
            # Fallback to default font
            fallback_path = os.path.join(self.font_directory, "NotoSans-Regular.ttf")
            
            if os.path.exists(fallback_path):
                logger.warning(f"Attempting fallback to: {fallback_path}")
                try:
                    font = ImageFont.truetype(fallback_path, size)
                    self.font_cache[cache_key] = font
                    logger.info(f"Successfully loaded fallback font at size {size}")
                    return font
                except Exception as fallback_error:
                    logger.error(f"Failed to load fallback font: {fallback_error}")
                    raise PosterGenerationError(f"Failed to load font {font_family} and fallback: {fallback_error}")
            else:
                logger.error(f"Fallback font not found: {fallback_path}")
                raise PosterGenerationError(f"Failed to load font: {font_family}")
    
    def _draw_header(
        self,
        draw: ImageDraw.ImageDraw,
        text: str,
        font: ImageFont.FreeTypeFont,
        y_offset: int
    ) -> int:
        """Draw announcement header with icon"""
        # Draw megaphone icon (using Unicode character)
        icon = "📢"
        icon_bbox = draw.textbbox((0, 0), icon, font=font)
        icon_width = icon_bbox[2] - icon_bbox[0]
        
        # Calculate centered position
        text_bbox = draw.textbbox((0, 0), text, font=font)
        text_width = text_bbox[2] - text_bbox[0]
        total_width = icon_width + 20 + text_width
        
        x_start = (self.WIDTH - total_width) // 2
        
        # Draw icon
        draw.text((x_start, y_offset), icon, font=font, fill=self.HEADER_COLOR)
        
        # Draw text
        draw.text(
            (x_start + icon_width + 20, y_offset),
            text, font=font, fill=self.HEADER_COLOR
        )
        
        return y_offset + (text_bbox[3] - text_bbox[1]) + 20
    
    def _draw_text_block(
        self,
        draw: ImageDraw.ImageDraw,
        text: str,
        font: ImageFont.FreeTypeFont,
        color: Tuple[int, int, int],
        y_offset: int,
        max_width: int,
        x_offset: int = None,
        align: str = 'left',
        rtl: bool = False
    ) -> int:
        """
        Draw text with word wrapping and alignment
        
        Args:
            draw: ImageDraw object
            text: Text to draw
            font: Font to use
            color: Text color
            y_offset: Starting y position
            max_width: Maximum width for text
            x_offset: X position (None for default padding)
            align: Text alignment ('left', 'center', 'right')
            rtl: Right-to-left text direction
            
        Returns:
            New y position after text
        """
        if x_offset is None:
            x_offset = self.PADDING
        
        # Split text into lines that fit within max_width
        lines = self._wrap_text(text, font, max_width, draw)
        
        for line in lines:
            bbox = draw.textbbox((0, 0), line, font=font)
            line_width = bbox[2] - bbox[0]
            line_height = bbox[3] - bbox[1]
            
            # Calculate x position based on alignment
            if align == 'center':
                x = (self.WIDTH - line_width) // 2
            elif align == 'right' or rtl:
                x = self.WIDTH - self.PADDING - line_width
            else:
                x = x_offset
            
            # Draw the line
            draw.text((x, y_offset), line, font=font, fill=color)
            y_offset += line_height + 8
        
        return y_offset
    
    def _wrap_text(
        self,
        text: str,
        font: ImageFont.FreeTypeFont,
        max_width: int,
        draw: ImageDraw.ImageDraw
    ) -> list:
        """Wrap text to fit within max_width"""
        if not text:
            return []
        
        words = text.split()
        lines = []
        current_line = []
        
        for word in words:
            test_line = ' '.join(current_line + [word])
            bbox = draw.textbbox((0, 0), test_line, font=font)
            width = bbox[2] - bbox[0]
            
            if width <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                current_line = [word]
        
        if current_line:
            lines.append(' '.join(current_line))
        
        return lines
    
    def _format_list(self, items) -> str:
        """Format list items as bullet points"""
        if isinstance(items, str):
            return items
        if isinstance(items, list):
            return '\n'.join(f"• {item}" for item in items)
        return str(items)
    
    def _get_announcement_text(self, language_code: str) -> str:
        """Get 'Announcement!' text in target language"""
        announcements = {
            'en': 'Announcement!',
            'hi': 'घोषणा!',
            'ta': 'அறிவிப்பு!',
            'te': 'ప్రకటన!',
            'kn': 'ಘೋಷಣೆ!',
            'ml': 'അറിയിപ്പ്!',
            'bn': 'ঘোষণা!',
            'gu': 'જાહેરાત!',
            'mr': 'घोषणा!',
            'pa': 'ਘੋਸ਼ਣਾ!',
            'ur': 'اعلان!',
            'or': 'ଘୋଷଣା!',
            'sa': 'घोषणा!',
            'ks': 'اعلان!',
            'hi-HR': 'घोषणा!',
            'brx': 'घोषणा!',
            'mni': 'ঘোষণা!',
        }
        return announcements.get(language_code, 'Announcement!')
    
    def _get_label(self, field: str, language_code: str) -> str:
        """Get field label in target language"""
        labels = {
            'eligibility': {
                'en': 'Who Can Apply',
                'hi': 'कौन आवेदन कर सकता है',
                'ta': 'யார் விண்ணப்பிக்கலாம்',
                'te': 'ఎవరు దరఖాస్తు చేసుకోవచ్చు',
                'kn': 'ಯಾರು ಅರ್ಜಿ ಸಲ್ಲಿಸಬಹುದು',
                'ml': 'ആർക്ക് അപേക്ഷിക്കാം',
                'bn': 'কে আবেদন করতে পারবে',
                'gu': 'કોણ અરજી કરી શકે છે',
                'mr': 'कोण अर्ज करू शकतो',
                'pa': 'ਕੌਣ ਅਰਜ਼ੀ ਦੇ ਸਕਦਾ ਹੈ',
                'ur': 'کون درخواست دے سکتا ہے',
                'or': 'କିଏ ଆବେଦନ କରିପାରିବେ',
            },
            'benefits': {
                'en': 'Benefits',
                'hi': 'लाभ',
                'ta': 'நன்மைகள்',
                'te': 'ప్రయోజనాలు',
                'kn': 'ಪ್ರಯೋಜನಗಳು',
                'ml': 'ആനുകൂല്യങ്ങൾ',
                'bn': 'সুবিধা',
                'gu': 'લાભો',
                'mr': 'फायदे',
                'pa': 'ਲਾਭ',
                'ur': 'فوائد',
                'or': 'ଲାଭ',
            },
            'how_to_apply': {
                'en': 'How to Apply',
                'hi': 'आवेदन कैसे करें',
                'ta': 'எப்படி விண்ணப்பிப்பது',
                'te': 'ఎలా దరఖాస్తు చేసుకోవాలి',
                'kn': 'ಹೇಗೆ ಅರ್ಜಿ ಸಲ್ಲಿಸಬೇಕು',
                'ml': 'എങ്ങനെ അപേക്ഷിക്കാം',
                'bn': 'কীভাবে আবেদন করবেন',
                'gu': 'કેવી રીતે અરજી કરવી',
                'mr': 'अर्ज कसा करावा',
                'pa': 'ਕਿਵੇਂ ਅਰਜ਼ੀ ਦੇਣੀ ਹੈ',
                'ur': 'کیسے درخواست دیں',
                'or': 'କିପରି ଆବେଦନ କରିବେ',
            }
        }
        return labels.get(field, {}).get(language_code, field.replace('_', ' ').title())
    
    def _get_footer_text(self, language_code: str) -> str:
        """Get footer text in target language"""
        footers = {
            'en': 'Government of India - Empowering Citizens',
            'hi': 'भारत सरकार - नागरिकों को सशक्त बनाना',
            'ta': 'இந்திய அரசு - குடிமக்களை வலுப்படுத்துதல்',
            'te': 'భారత ప్రభుత్వం - పౌరులకు శక్తినివ్వడం',
            'kn': 'ಭಾರತ ಸರ್ಕಾರ - ನಾಗರಿಕರನ್ನು ಸಬಲೀಕರಣಗೊಳಿಸುವುದು',
            'ml': 'ഇന്ത്യാ ഗവൺമെന്റ് - പൗരന്മാരെ ശാക്തീകരിക്കുന്നു',
            'bn': 'ভারত সরকার - নাগরিকদের ক্ষমতায়ন',
            'gu': 'ભારત સરકાર - નાગરિકોને સશક્ત બનાવવું',
            'mr': 'भारत सरकार - नागरिकांना सक्षम करणे',
            'pa': 'ਭਾਰਤ ਸਰਕਾਰ - ਨਾਗਰਿਕਾਂ ਨੂੰ ਸਸ਼ਕਤ ਬਣਾਉਣਾ',
            'ur': 'حکومت ہند - شہریوں کو بااختیار بنانا',
            'or': 'ଭାରତ ସରକାର - ନାଗରିକମାନଙ୍କୁ ସଶକ୍ତ କରିବା',
        }
        return footers.get(language_code, 'Government of India')
    
    def _image_to_bytes(self, img: Image.Image) -> bytes:
        """Convert PIL Image to PNG bytes"""
        buffer = BytesIO()
        img.save(buffer, format='PNG', optimize=True)
        return buffer.getvalue()
