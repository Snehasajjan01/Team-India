"""
Configuration management for Lambda functions
"""
import os
from typing import Optional


class Config:
    """Configuration class for environment variables"""
    
    def __init__(self):
        self.environment = os.getenv('ENVIRONMENT', 'dev')
        self.input_bucket = os.getenv('INPUT_BUCKET')
        self.output_bucket = os.getenv('OUTPUT_BUCKET')
        self.jobs_table = os.getenv('JOBS_TABLE')
        self.queue_url = os.getenv('QUEUE_URL')
        self.sns_topic_arn = os.getenv('SNS_TOPIC_ARN')
        self.region = os.getenv('AWS_REGION', 'us-east-1')
        
    def validate(self) -> None:
        """Validate required configuration"""
        required = {
            'INPUT_BUCKET': self.input_bucket,
            'OUTPUT_BUCKET': self.output_bucket,
            'JOBS_TABLE': self.jobs_table,
        }
        
        missing = [k for k, v in required.items() if not v]
        if missing:
            raise ValueError(f"Missing required environment variables: {', '.join(missing)}")


# Global config instance
config = Config()
