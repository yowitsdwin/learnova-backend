import os
from decouple import config
import boto3
from botocore.exceptions import ClientError

def test_s3_connection():
    # Load settings from .env
    aws_access_key_id = config('AWS_ACCESS_KEY_ID')
    aws_secret_access_key = config('AWS_SECRET_ACCESS_KEY')
    region_name = config('AWS_S3_REGION_NAME')
    bucket_name = config('AWS_STORAGE_BUCKET_NAME')
    endpoint_url = config('AWS_S3_ENDPOINT_URL', default=None)

    print(f"Connecting to S3 bucket: {bucket_name} in {region_name}")
    if endpoint_url and endpoint_url != "None":
        print(f"Using endpoint URL: {endpoint_url} (WARNING: This should be empty for real AWS!)")

    try:
        s3 = boto3.client(
            's3',
            aws_access_key_id=aws_access_key_id,
            aws_secret_access_key=aws_secret_access_key,
            region_name=region_name,
            endpoint_url=endpoint_url if endpoint_url and endpoint_url != "None" else None,
        )

        # Attempt to list objects
        print("\nAttempting to list objects in bucket...")
        response = s3.list_objects_v2(Bucket=bucket_name, MaxKeys=5)
        
        if 'Contents' in response:
            print("Successfully connected and listed objects.")
            for obj in response['Contents']:
                print(f" - {obj['Key']}")
        else:
            print("Successfully connected. Bucket exists but is currently empty.")
            
        print("\n✅ LIVE S3 CONNECTIVITY TEST PASSED!")
    except ClientError as e:
        print("\n❌ AWS ClientError occurred:")
        print(e.response['Error']['Message'])
    except Exception as e:
        print("\n❌ An unexpected error occurred:")
        print(str(e))

if __name__ == '__main__':
    test_s3_connection()
