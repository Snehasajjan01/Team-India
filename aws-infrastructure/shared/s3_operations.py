import boto3

class S3Operations:

    def __init__(self, region):
        self.s3 = boto3.client("s3", region_name=region)

    def upload_pdf(self, data, bucket, key):

        self.s3.put_object(
            Bucket=bucket,
            Key=key,
            Body=data,
            ContentType="application/pdf"
        )

    def delete_object(self, bucket, key):

        self.s3.delete_object(
            Bucket=bucket,
            Key=key
        )