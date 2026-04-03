import boto3

s3 = boto3.client(
    's3', 
    endpoint_url='http://localhost:4566',
    aws_access_key_id='test-access-key',
    aws_secret_access_key='test-secret-key',
    region_name='us-east-1'
)
try:
    s3.create_bucket(Bucket='learnova-resources')
    print("Created mocked S3 bucket: learnova-resources")
except Exception as e:
    print("Bucket already exists or error:", e)
