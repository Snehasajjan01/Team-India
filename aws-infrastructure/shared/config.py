import os

class Config:
    def __init__(self):
        self.region = os.environ.get("AWS_REGION", "ap-south-1")
        self.jobs_table = os.environ.get("JOBS_TABLE")
        self.input_bucket = os.environ.get("INPUT_BUCKET")
        self.output_bucket = os.environ.get("OUTPUT_BUCKET")
        self.queue_url = os.environ.get("QUEUE_URL")

    def validate(self):
        if not self.jobs_table:
            raise ValueError("JOBS_TABLE not set")

config = Config()