"""
Data models for AI Bharat application
"""
import time
from datetime import datetime, timedelta
from typing import Dict, Optional, List
from enum import Enum
import boto3
from botocore.exceptions import ClientError
import logging

logger = logging.getLogger(__name__)


class JobStatus(str, Enum):
    """Job status enumeration"""
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    EXPIRED = "expired"


class Job:
    """Job data model"""
    
    def __init__(
        self,
        job_id: str,
        status: JobStatus,
        language: str,
        created_at: str,
        updated_at: str,
        pdf_s3_key: Optional[str] = None,
        user_id: Optional[str] = None,
        outputs: Optional[Dict[str, str]] = None,
        error_message: Optional[str] = None,
        processing_time_ms: Optional[int] = None,
        ttl: Optional[int] = None
    ):
        self.job_id = job_id
        self.status = status
        self.language = language
        self.created_at = created_at
        self.updated_at = updated_at
        self.pdf_s3_key = pdf_s3_key
        self.user_id = user_id
        self.outputs = outputs or {}
        self.error_message = error_message
        self.processing_time_ms = processing_time_ms
        self.ttl = ttl
    
    def to_dict(self) -> Dict:
        """Convert job to dictionary for DynamoDB"""
        item = {
            'job_id': self.job_id,
            'status': self.status.value if isinstance(self.status, JobStatus) else self.status,
            'language': self.language,
            'created_at': self.created_at,
            'updated_at': self.updated_at,
        }
        
        if self.pdf_s3_key:
            item['pdf_s3_key'] = self.pdf_s3_key
        if self.user_id:
            item['user_id'] = self.user_id
        if self.outputs:
            item['outputs'] = self.outputs
        if self.error_message:
            item['error_message'] = self.error_message
        if self.processing_time_ms is not None:
            item['processing_time_ms'] = self.processing_time_ms
        if self.ttl:
            item['ttl'] = self.ttl
        
        return item
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Job':
        """Create job from DynamoDB item"""
        return cls(
            job_id=data['job_id'],
            status=JobStatus(data['status']),
            language=data['language'],
            created_at=data['created_at'],
            updated_at=data['updated_at'],
            pdf_s3_key=data.get('pdf_s3_key'),
            user_id=data.get('user_id'),
            outputs=data.get('outputs', {}),
            error_message=data.get('error_message'),
            processing_time_ms=data.get('processing_time_ms'),
            ttl=data.get('ttl')
        )


class JobRepository:
    """Repository for job data operations"""
    
    def __init__(self, table_name: str, region: str = 'us-east-1'):
        self.dynamodb = boto3.resource('dynamodb', region_name=region)
        self.table = self.dynamodb.Table(table_name)
        self.table_name = table_name
    
    def create_job(
        self,
        job_id: str,
        language: str,
        pdf_s3_key: str,
        user_id: Optional[str] = None,
        ttl_days: int = 7
    ) -> Job:
        """Create a new job record"""
        now = datetime.utcnow().isoformat() + 'Z'
        ttl = int((datetime.utcnow() + timedelta(days=ttl_days)).timestamp())
        
        job = Job(
            job_id=job_id,
            status=JobStatus.QUEUED,
            language=language,
            created_at=now,
            updated_at=now,
            pdf_s3_key=pdf_s3_key,
            user_id=user_id,
            ttl=ttl
        )
        
        try:
            self.table.put_item(Item=job.to_dict())
            logger.info(f"Created job {job_id}")
            return job
        except ClientError as e:
            logger.error(f"Failed to create job {job_id}: {e}")
            raise
    
    def get_job(self, job_id: str) -> Optional[Job]:
        """Get job by ID"""
        try:
            response = self.table.get_item(Key={'job_id': job_id})
            if 'Item' in response:
                return Job.from_dict(response['Item'])
            return None
        except ClientError as e:
            logger.error(f"Failed to get job {job_id}: {e}")
            raise
    
    def update_job(
        self,
        job_id: str,
        status: Optional[JobStatus] = None,
        outputs: Optional[Dict[str, str]] = None,
        error_message: Optional[str] = None,
        processing_time_ms: Optional[int] = None
    ) -> Job:
        """Update job status and attributes"""
        now = datetime.utcnow().isoformat() + 'Z'
        
        update_expression = "SET updated_at = :updated_at"
        expression_values = {':updated_at': now}
        
        if status:
            update_expression += ", #status = :status"
            expression_values[':status'] = status.value if isinstance(status, JobStatus) else status
        
        if outputs:
            update_expression += ", outputs = :outputs"
            expression_values[':outputs'] = outputs
        
        if error_message:
            update_expression += ", error_message = :error_message"
            expression_values[':error_message'] = error_message
        
        if processing_time_ms is not None:
            update_expression += ", processing_time_ms = :processing_time_ms"
            expression_values[':processing_time_ms'] = processing_time_ms
        
        try:
            response = self.table.update_item(
                Key={'job_id': job_id},
                UpdateExpression=update_expression,
                ExpressionAttributeNames={'#status': 'status'} if status else None,
                ExpressionAttributeValues=expression_values,
                ReturnValues='ALL_NEW'
            )
            logger.info(f"Updated job {job_id} to status {status}")
            return Job.from_dict(response['Attributes'])
        except ClientError as e:
            logger.error(f"Failed to update job {job_id}: {e}")
            raise
    
    def query_by_user(
        self,
        user_id: str,
        limit: int = 100
    ) -> List[Job]:
        """Query jobs by user ID"""
        try:
            response = self.table.query(
                IndexName='user_id-created_at-index',
                KeyConditionExpression='user_id = :user_id',
                ExpressionAttributeValues={':user_id': user_id},
                Limit=limit,
                ScanIndexForward=False  # Most recent first
            )
            return [Job.from_dict(item) for item in response.get('Items', [])]
        except ClientError as e:
            logger.error(f"Failed to query jobs for user {user_id}: {e}")
            raise
    
    def query_by_status(
        self,
        status: JobStatus,
        limit: int = 100
    ) -> List[Job]:
        """Query jobs by status"""
        try:
            response = self.table.query(
                IndexName='status-created_at-index',
                KeyConditionExpression='#status = :status',
                ExpressionAttributeNames={'#status': 'status'},
                ExpressionAttributeValues={':status': status.value},
                Limit=limit,
                ScanIndexForward=False  # Most recent first
            )
            return [Job.from_dict(item) for item in response.get('Items', [])]
        except ClientError as e:
            logger.error(f"Failed to query jobs with status {status}: {e}")
            raise


    def fail_job(self, job_id: str, error_message: str) -> Job:
        """Mark job as failed with error message"""
        return self.update_job(
            job_id=job_id,
            status=JobStatus.FAILED,
            error_message=error_message
        )

    def complete_job(
        self,
        job_id: str,
        outputs: Dict[str, str],
        processing_time_ms: Optional[int] = None
    ) -> Job:
        """Mark job as completed with outputs"""
        return self.update_job(
            job_id=job_id,
            status=JobStatus.COMPLETED,
            outputs=outputs,
            processing_time_ms=processing_time_ms
        )
    
    def update_job_status(self, job_id: str, status: JobStatus) -> Job:
        """Update only job status"""
        return self.update_job(job_id=job_id, status=status)
