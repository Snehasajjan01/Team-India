"""
Status Lambda handler - Query job status and return output links
"""
import json
import os
import sys
import logging
from typing import Dict, Any, Optional
from decimal import Decimal

# Add shared modules to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'shared'))

from config import config
from models import JobRepository, JobStatus
from s3_operations import S3Operations

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Initialize clients
job_repo = JobRepository(config.jobs_table, config.region)
s3_ops = S3Operations(config.region)


def decimal_to_number(obj):
    """Convert Decimal objects to int or float for JSON serialization"""
    if isinstance(obj, Decimal):
        return int(obj) if obj % 1 == 0 else float(obj)
    raise TypeError


def generate_output_urls(outputs: Dict[str, str], expiration: int = 3600) -> Dict[str, str]:
    """
    Generate pre-signed URLs for all output files
    
    Args:
        outputs: Dictionary of output S3 keys
        expiration: URL expiration time in seconds
        
    Returns:
        Dictionary of output URLs with _url suffix
    """
    urls = {}
    
    for output_type, s3_key in outputs.items():
        try:
            url = s3_ops.generate_presigned_url(
                config.output_bucket,
                s3_key,
                expiration
            )
            if url:
                # Remove _s3_key suffix and add _url suffix
                clean_type = output_type.replace('_s3_key', '_url')
                urls[clean_type] = url
        except Exception as e:
            logger.error(f"Failed to generate URL for {output_type}: {e}")
    
    return urls


def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Status Lambda handler
    
    Returns job status and pre-signed URLs for outputs
    """
    try:
        # Validate configuration
        config.validate()
        
        # Extract job_id from path parameters
        path_parameters = event.get('pathParameters', {})
        job_id = path_parameters.get('job_id')
        
        if not job_id:
            return {
                'statusCode': 400,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                },
                'body': json.dumps({
                    'error': {
                        'code': 'MISSING_PARAMETER',
                        'message': 'Missing required parameter: job_id'
                    }
                })
            }
        
        # Query job from DynamoDB
        job = job_repo.get_job(job_id)
        
        if not job:
            return {
                'statusCode': 404,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                },
                'body': json.dumps({
                    'error': {
                        'code': 'JOB_NOT_FOUND',
                        'message': f'Job {job_id} not found'
                    }
                })
            }
        
        # Build response
        response_data = {
            'job_id': job.job_id,
            'status': job.status.value if isinstance(job.status, JobStatus) else job.status,
            'language': job.language,
            'created_at': job.created_at,
            'updated_at': job.updated_at
        }
        
        # Add processing time if available
        if job.processing_time_ms is not None:
            response_data['processing_time_ms'] = job.processing_time_ms
        
        # Add error message if failed
        if job.error_message:
            response_data['error_message'] = job.error_message
        
        # Generate pre-signed URLs for completed jobs
        if job.status == JobStatus.COMPLETED and job.outputs:
            try:
                output_urls = generate_output_urls(job.outputs)
                response_data['outputs'] = output_urls
                logger.info(f"Generated {len(output_urls)} output URLs for job {job_id}")
            except Exception as e:
                logger.error(f"Failed to generate output URLs: {e}")
                # Don't fail the request, just omit URLs
        
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*',
                'Cache-Control': 'no-cache' if job.status in [JobStatus.QUEUED, JobStatus.PROCESSING] else 'max-age=300'
            },
            'body': json.dumps(response_data, default=decimal_to_number)
        }
        
    except Exception as e:
        logger.error(f"Status Lambda error: {e}", exc_info=True)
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
