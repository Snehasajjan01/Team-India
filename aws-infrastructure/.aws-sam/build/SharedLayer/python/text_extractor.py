"""
Text extraction module for PDF processing
Adapted for Lambda environment with enhanced error handling
"""
from __future__ import annotations

from io import BytesIO
from typing import Optional
import logging

from PyPDF2 import PdfReader

try:
    from pdfminer.high_level import extract_text as _pdfminer_extract_text
except Exception:
    _pdfminer_extract_text = None

logger = logging.getLogger(__name__)


class PDFProcessingError(Exception):
    """Custom exception for PDF processing errors"""
    pass


def looks_garbled(text: str) -> bool:
    """
    Check if extracted text appears garbled or corrupted
    
    Args:
        text: Extracted text to check
        
    Returns:
        True if text appears garbled, False otherwise
    """
    if not text:
        return True
    
    sample = text[:4000]
    
    # Check for CID font issues
    if "cid:" in sample.lower():
        return True
    
    # Check for replacement characters
    bad_chars = sample.count("�")
    if bad_chars >= 3:
        return True
    
    # Check for excessive special characters with few letters
    special_chars = ["~", "`", "\\", "{", "}", "|"]
    if any(ch in sample for ch in special_chars) and sum(ch.isalpha() for ch in sample) < 30:
        return True
    
    # Check for very few spaces (often indicates extraction junk)
    if len(sample) > 800 and sample.count(" ") < 20:
        return True
    
    return False


def extract_text_from_pdf_bytes(pdf_bytes: bytes) -> str:
    """
    Extract text from PDF bytes with fallback mechanisms
    
    Args:
        pdf_bytes: PDF file as bytes
        
    Returns:
        Extracted text as string
        
    Raises:
        PDFProcessingError: If PDF cannot be processed
    """
    if not pdf_bytes:
        raise PDFProcessingError("Empty PDF bytes provided")
    
    if not pdf_bytes.startswith(b'%PDF'):
        raise PDFProcessingError("Invalid PDF file (missing PDF header)")
    
    parts: list[str] = []
    text = ""
    
    # Try PyPDF2 first
    try:
        reader = PdfReader(BytesIO(pdf_bytes))
        
        if len(reader.pages) == 0:
            raise PDFProcessingError("PDF has no pages")
        
        for page_num, page in enumerate(reader.pages):
            try:
                page_text = page.extract_text() or ""
                if page_text.strip():
                    parts.append(page_text)
            except Exception as e:
                logger.warning(f"Failed to extract text from page {page_num + 1}: {e}")
                continue
        
        text = "\n\n".join(parts).strip()
        logger.info(f"Extracted {len(text)} characters using PyPDF2")
        
    except Exception as e:
        logger.warning(f"PyPDF2 extraction failed: {e}")
        text = ""
    
    # Fallback to pdfminer if text is garbled or empty
    if (looks_garbled(text) or not text) and _pdfminer_extract_text is not None:
        try:
            logger.info("Attempting pdfminer fallback extraction")
            alt = _pdfminer_extract_text(BytesIO(pdf_bytes)) or ""
            alt = alt.strip()
            
            if alt and not looks_garbled(alt):
                logger.info(f"Extracted {len(alt)} characters using pdfminer")
                return alt
            
            if alt and len(alt) > len(text):
                logger.info(f"Using pdfminer result ({len(alt)} chars) over PyPDF2 ({len(text)} chars)")
                return alt
                
        except Exception as e:
            logger.warning(f"pdfminer extraction failed: {e}")
    
    # Check if we got any usable text
    if not text or len(text.strip()) < 10:
        raise PDFProcessingError(
            "Could not extract readable text from PDF. "
            "The PDF may be image-only or corrupted."
        )
    
    if looks_garbled(text):
        raise PDFProcessingError(
            "Extracted text appears corrupted or garbled. "
            "The PDF may have encoding issues."
        )
    
    return text


def extract_text_from_s3(s3_client, bucket: str, key: str) -> str:
    """
    Extract text from PDF stored in S3
    
    Args:
        s3_client: Boto3 S3 client
        bucket: S3 bucket name
        key: S3 object key
        
    Returns:
        Extracted text as string
        
    Raises:
        PDFProcessingError: If PDF cannot be processed
    """
    try:
        response = s3_client.get_object(Bucket=bucket, Key=key)
        pdf_bytes = response['Body'].read()
        return extract_text_from_pdf_bytes(pdf_bytes)
    except Exception as e:
        logger.error(f"Failed to extract text from S3 object s3://{bucket}/{key}: {e}")
        raise PDFProcessingError(f"Failed to process PDF from S3: {str(e)}")
