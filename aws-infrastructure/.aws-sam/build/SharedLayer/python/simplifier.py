"""
Text simplification module for AI Bharat
Simplifies complex government scheme text into accessible language
"""
import re
from typing import List


def simplify_text(text: str, target_language: str = 'en', max_words: int = 150) -> str:
    """
    Simplify text to make it more accessible
    
    Args:
        text: Input text to simplify
        target_language: Target language code (en, hi, kn, te, ta)
        max_words: Maximum word count for output (default: 150)
    
    Returns:
        Simplified text within word limit
    """
    # Remove extra whitespace and newlines
    text = re.sub(r'\s+', ' ', text).strip()
    
    # Remove special characters but keep basic punctuation
    text = re.sub(r'[^\w\s.,!?-]', '', text)
    
    # Split into sentences
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if s.strip()]
    
    # Build simplified text within word limit
    simplified_sentences = []
    word_count = 0
    
    for sentence in sentences:
        words = sentence.split()
        sentence_word_count = len(words)
        
        # Check if adding this sentence exceeds limit
        if word_count + sentence_word_count <= max_words:
            simplified_sentences.append(sentence)
            word_count += sentence_word_count
        else:
            # Add partial sentence to reach word limit
            remaining_words = max_words - word_count
            if remaining_words > 0:
                partial = ' '.join(words[:remaining_words])
                simplified_sentences.append(partial)
            break
    
    # Join sentences
    result = '. '.join(simplified_sentences)
    
    # Ensure it ends with punctuation
    if result and not result.endswith(('.', '!', '?')):
        result += '.'
    
    return result


def remove_jargon(text: str, language: str = 'en') -> str:
    """
    Remove technical jargon and replace with simple terms
    
    Args:
        text: Input text
        language: Language code
    
    Returns:
        Text with jargon replaced
    """
    # Common jargon replacements (English)
    jargon_map = {
        'utilize': 'use',
        'facilitate': 'help',
        'implement': 'do',
        'commence': 'start',
        'terminate': 'end',
        'endeavor': 'try',
        'pursuant to': 'according to',
        'heretofore': 'before',
        'henceforth': 'from now on',
        'aforementioned': 'mentioned',
        'notwithstanding': 'despite',
        'subsequent': 'next',
        'prior to': 'before',
        'in order to': 'to',
        'with regard to': 'about',
        'in the event that': 'if',
    }
    
    # Apply replacements (case-insensitive)
    for jargon, simple in jargon_map.items():
        pattern = re.compile(re.escape(jargon), re.IGNORECASE)
        text = pattern.sub(simple, text)
    
    return text


def extract_key_points(text: str, max_points: int = 5) -> List[str]:
    """
    Extract key points from text
    
    Args:
        text: Input text
        max_points: Maximum number of points to extract
    
    Returns:
        List of key points
    """
    # Split into sentences
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if s.strip() and len(s.split()) >= 5]
    
    # Take first N sentences as key points
    key_points = sentences[:max_points]
    
    return key_points
