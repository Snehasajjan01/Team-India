"""
S3 operations for AI Bharat application
"""
import boto3
from botocore.exceptions import ClientError
from typing import Optional, Dict
import logging
import time
import random

logger = logging.getLogger(__name__)


class S3Operations:
    """S3 operations with retry logic"""
    
    def __init__(self, region: str = 'us-east-1'):
        self.s3_client = boto3.client('s3', region_name=region)
        self.region = region
    
    def upload_pdf(
        self,
        pdf_bytes: bytes,
        bucket: str,
        key: str,
        max_retries: int = 3
    ) -> bool:
        """Upload PDF to S3 with retry logic"""
        for attempt in range(max_retries):
            try:
                self.s3_client.put_object(
                    Bucket=bucket,
                    Key=key,
                    Body=pdf_bytes,
                    ContentType='application/pdf',
                    ServerSideEncryption='AES256'
                )
                logger.info(f"Uploaded PDF to s3://{bucket}/{key}")
                return True
            except ClientError as e:
                logger.warning(f"Upload attempt {attempt + 1} failed: {e}")
                if attempt < max_retries - 1:
                    time.sleep(self._calculate_backoff(attempt))
                else:
                    logger.error(f"Failed to upload PDF after {max_retries} attempts")
                    raise
        return False
    
    def download_pdf(
        self,
        bucket: str,
        key: str,
        max_retries: int = 3
    ) -> Optional[bytes]:
        """Download PDF from S3 with retry logic"""
        for attempt in range(max_retries):
            try:
                response = self.s3_client.get_object(Bucket=bucket, Key=key)
                pdf_bytes = response['Body'].read()
                logger.info(f"Downloaded PDF from s3://{bucket}/{key}")
                return pdf_bytes
            except ClientError as e:
                logger.warning(f"Download attempt {attempt + 1} failed: {e}")
                if attempt < max_retries - 1:
                    time.sleep(self._calculate_backoff(attempt))
                else:
                    logger.error(f"Failed to download PDF after {max_retries} attempts")
                    raise
        return None
    
    def upload_output(
        self,
        content: bytes,
        bucket: str,
        key: str,
        content_type: str,
        max_retries: int = 3
    ) -> bool:
        """Upload output file to S3 with retry logic and UTF-8 charset"""
        for attempt in range(max_retries):
            try:
                # Add charset=utf-8 for text-based content types
                if content_type in ['application/json', 'text/plain']:
                    content_type = f"{content_type}; charset=utf-8"
                
                self.s3_client.put_object(
                    Bucket=bucket,
                    Key=key,
                    Body=content,
                    ContentType=content_type,
                    ContentEncoding='utf-8',  # Explicit UTF-8 encoding
                    ServerSideEncryption='AES256'
                )
                logger.info(f"Uploaded output to s3://{bucket}/{key} with content-type: {content_type}")
                return True
            except ClientError as e:
                logger.warning(f"Upload attempt {attempt + 1} failed: {e}")
                if attempt < max_retries - 1:
                    time.sleep(self._calculate_backoff(attempt))
                else:
                    logger.error(f"Failed to upload output after {max_retries} attempts")
                    raise
        return False
    
    def generate_presigned_url(
        self,
        bucket: str,
        key: str,
        expiration: int = 3600
    ) -> Optional[str]:
        """Generate pre-signed URL for S3 object"""
        try:
            url = self.s3_client.generate_presigned_url(
                'get_object',
                Params={'Bucket': bucket, 'Key': key},
                ExpiresIn=expiration
            )
            logger.info(f"Generated pre-signed URL for s3://{bucket}/{key}")
            return url
        except ClientError as e:
            logger.error(f"Failed to generate pre-signed URL: {e}")
            return None
    
    def check_object_exists(
        self,
        bucket: str,
        key: str
    ) -> bool:
        """Check if object exists in S3"""
        try:
            self.s3_client.head_object(Bucket=bucket, Key=key)
            return True
        except ClientError as e:
            if e.response['Error']['Code'] == '404':
                return False
            logger.error(f"Error checking object existence: {e}")
            raise
    
    def delete_object(
        self,
        bucket: str,
        key: str
    ) -> bool:
        """Delete object from S3"""
        try:
            self.s3_client.delete_object(Bucket=bucket, Key=key)
            logger.info(f"Deleted object s3://{bucket}/{key}")
            return True
        except ClientError as e:
            logger.error(f"Failed to delete object: {e}")
            return False
    
    def _calculate_backoff(
        self,
        attempt: int,
        base_delay: float = 1.0,
        max_delay: float = 60.0,
        exponential_base: float = 2.0
    ) -> float:
        """Calculate exponential backoff with jitter"""
        delay = min(base_delay * (exponential_base ** attempt), max_delay)
        jitter = delay * 0.1 * (2 * random.random() - 1)
        return delay + jitter
