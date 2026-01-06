import boto3
from app.config import settings

s3 = boto3.client(
    's3',
    aws_access_key_id=settings.AWS_ACCESS_KEY,
    aws_secret_access_key=settings.AWS_SECRET_KEY,
    region_name=settings.AWS_REGION
)

def upload_file_to_s3(file, bucket, key):
    s3.upload_fileobj(file, bucket, key)
