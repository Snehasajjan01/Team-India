"""
Upload Lambda handler - Validates and accepts PDF uploads
"""
import json
import base64
import uuid
import os
import sys
import logging
from typing import Dict, Any

import boto3
from botocore.exceptions import ClientError

# Import from Lambda Layer (mounted at /opt/python/)
from config import config
from models import JobRepository
from s3_operations import S3Operations

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Initialize AWS clients
sqs_client = boto3.client('sqs')
job_repo = JobRepository(config.jobs_table, config.region)
s3_ops = S3Operations(config.region)

# Supported languages (7 Indian languages)
SUPPORTED_LANGUAGES = ['en', 'hi', 'kn', 'te', 'ta', 'ml', 'mr']

# File size limit (10MB)
MAX_FILE_SIZE = 10 * 1024 * 1024


class ValidationError(Exception):
    """Custom validation error"""
    pass


def validate_pdf(pdf_bytes: bytes, filename: str) -> None:
    """Validate PDF file"""
    # Check file size
    if len(pdf_bytes) > MAX_FILE_SIZE:
        raise ValidationError(f"File too large (max {MAX_FILE_SIZE / 1024 / 1024}MB)")
    
    # Check file extension
    if not filename.lower().endswith('.pdf'):
        raise ValidationError("Invalid file type (must be PDF)")
    
    # Check PDF magic bytes
    if not pdf_bytes.startswith(b'%PDF'):
        raise ValidationError("Invalid PDF file")
    
    # Check for potentially malicious content
    if b'<script>' in pdf_bytes or b'javascript:' in pdf_bytes:
        raise ValidationError("Potentially malicious content detected")
    
    logger.info(f"PDF validation passed for {filename}")


def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Upload Lambda handler
    
    Two modes:
    1. GET request: Generate presigned URL for direct S3 upload
    2. POST request: Process uploaded file and create job
    """
    try:
        # Validate configuration
        config.validate()
        
        http_method = event.get('httpMethod', 'POST')
        
        # Mode 1: Generate presigned URL for upload
        if http_method == 'GET':
            return handle_presigned_url_request(event)
        
        # Mode 2: Process upload and create job
        elif http_method == 'POST':
            return handle_upload_request(event)
        
        else:
            return {
                'statusCode': 405,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                },
                'body': json.dumps({
                    'error': {
                        'code': 'METHOD_NOT_ALLOWED',
                        'message': 'Only GET and POST methods are supported'
                    }
                })
            }
    
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'error': {
                    'code': 'INTERNAL_ERROR',
                    'message': 'An unexpected error occurred'
                }
            })
        }


def handle_presigned_url_request(event: Dict[str, Any]) -> Dict[str, Any]:
    """Generate presigned URL for direct S3 upload"""
    try:
        # Parse query parameters
        params = event.get('queryStringParameters', {}) or {}
        language = params.get('language', 'en')
        filename = params.get('filename', 'document.pdf')
        
        # Validate language
        if language not in SUPPORTED_LANGUAGES:
            return {
                'statusCode': 400,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                },
                'body': json.dumps({
                    'error': {
                        'code': 'INVALID_LANGUAGE',
                        'message': f'Unsupported language code. Must be one of: {", ".join(SUPPORTED_LANGUAGES)}'
                    }
                })
            }
        
        # Generate unique job ID
        job_id = str(uuid.uuid4())
        pdf_s3_key = f"input/{job_id}.pdf"
        
        # Generate presigned URL for upload (valid for 15 minutes)
        s3_client = boto3.client('s3', region_name=config.region)
        presigned_url = s3_client.generate_presigned_url(
            'put_object',
            Params={
                'Bucket': config.input_bucket,
                'Key': pdf_s3_key,
                'ContentType': 'application/pdf'
            },
            ExpiresIn=900  # 15 minutes
        )
        
        logger.info(f"Generated presigned URL for job {job_id}")
        
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'job_id': job_id,
                'upload_url': presigned_url,
                'pdf_s3_key': pdf_s3_key,
                'language': language,
                'expires_in': 900
            })
        }
    
    except Exception as e:
        logger.error(f"Failed to generate presigned URL: {e}", exc_info=True)
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'error': {
                    'code': 'PRESIGNED_URL_FAILED',
                    'message': 'Failed to generate upload URL'
                }
            })
        }


def handle_upload_request(event: Dict[str, Any]) -> Dict[str, Any]:
    """Process uploaded file and create job"""
    try:
        # Parse request body
        body = json.loads(event.get('body', '{}'))
        
        # Extract parameters
        job_id = body.get('job_id')
        language = body.get('language', 'en')
        user_id = body.get('user_id')
        pdf_s3_key = body.get('pdf_s3_key')
        
        # Validate required parameters
        if not job_id or not pdf_s3_key:
            return {
                'statusCode': 400,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                },
                'body': json.dumps({
                    'error': {
                        'code': 'MISSING_PARAMETER',
                        'message': 'Missing required parameters: job_id and pdf_s3_key'
                    }
                })
            }
        
        # Validate language
        if language not in SUPPORTED_LANGUAGES:
            return {
                'statusCode': 400,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                },
                'body': json.dumps({
                    'error': {
                        'code': 'INVALID_LANGUAGE',
                        'message': f'Unsupported language code. Must be one of: {", ".join(SUPPORTED_LANGUAGES)}'
                    }
                })
            }
        
        # Verify PDF exists in S3
        s3_client = boto3.client('s3', region_name=config.region)
        try:
            response = s3_client.head_object(Bucket=config.input_bucket, Key=pdf_s3_key)
            file_size = response['ContentLength']
            
            # Validate file size
            if file_size > MAX_FILE_SIZE:
                s3_ops.delete_object(config.input_bucket, pdf_s3_key)
                return {
                    'statusCode': 400,
                    'headers': {
                        'Content-Type': 'application/json',
                        'Access-Control-Allow-Origin': '*'
                    },
                    'body': json.dumps({
                        'error': {
                            'code': 'FILE_TOO_LARGE',
                            'message': f'File too large (max {MAX_FILE_SIZE / 1024 / 1024}MB)'
                        }
                    })
                }
            
            logger.info(f"Verified PDF exists in S3: {pdf_s3_key} ({file_size} bytes)")
        
        except ClientError as e:
            if e.response['Error']['Code'] == '404':
                return {
                    'statusCode': 404,
                    'headers': {
                        'Content-Type': 'application/json',
                        'Access-Control-Allow-Origin': '*'
                    },
                    'body': json.dumps({
                        'error': {
                            'code': 'FILE_NOT_FOUND',
                            'message': 'PDF file not found in S3'
                        }
                    })
                }
            raise
        
        # Create job record in DynamoDB
        try:
            job = job_repo.create_job(
                job_id=job_id,
                language=language,
                pdf_s3_key=pdf_s3_key,
                user_id=user_id
            )
        except ClientError as e:
            logger.error(f"Failed to create job record: {e}")
            # Clean up uploaded PDF
            s3_ops.delete_object(config.input_bucket, pdf_s3_key)
            return {
                'statusCode': 500,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                },
                'body': json.dumps({
                    'error': {
                        'code': 'DATABASE_ERROR',
                        'message': 'Failed to create job record'
                    }
                })
            }
        
        # Send message to SQS queue
        try:
            message_body = json.dumps({
                'job_id': job_id,
                'language': language,
                'pdf_s3_key': pdf_s3_key
            })
            
            sqs_client.send_message(
                QueueUrl=config.queue_url,
                MessageBody=message_body
            )
            logger.info(f"Sent job {job_id} to processing queue")
        except ClientError as e:
            logger.error(f"Failed to send message to SQS: {e}")
            # Job is created but not queued - will need manual intervention
        
        # Return success response
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'job_id': job_id,
                'status': job.status.value,
                'created_at': job.created_at
            })
        }
    
    except Exception as e:
        logger.error(f"Unexpected error in upload request: {e}", exc_info=True)
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'error': {
                    'code': 'INTERNAL_ERROR',
                    'message': 'An unexpected error occurred'
                }
            })
        }
