import os
import requests
import boto3

# 1. Create the bucket in localstack natively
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

base_url = 'http://localhost:8000/api'
resp = requests.post(f"{base_url}/auth/login/", json={"email": "admin@cec.edu.ph", "password": "admin1234"})
token = resp.json().get('access')
headers = {'Authorization': f'Bearer {token}'}

# Get Subject ID
subjects_resp = requests.get(f"{base_url}/curriculum/subjects/", headers=headers)
subject_id = subjects_resp.json()[0]['id']

# Create dummy PDF
with open('test_s3_upload.pdf', 'wb') as f:
    f.write(b'%PDF-1.4\n% Dummy PDF for LearNova S3 Testing')

# Test Upload
files = {'file': open('test_s3_upload.pdf', 'rb')}
data = {
    'title': 'Test Cloud Storage Document',
    'description': 'Verifying AWS signed URL behavior',
    'subject': subject_id
}

print("\nUploading to /api/resources/upload/ ...")
upload_resp = requests.post(f"{base_url}/resources/upload/", headers=headers, files=files, data=data) 
print("Upload Status Code:", upload_resp.status_code)

if upload_resp.status_code == 201:
    res_data = upload_resp.json()
    print("Upload Response URL Data:")
    print(res_data.get('file'))
    
    # Confirm presigned signature is attached dynamically:
    if 'AWSAccessKeyId' in res_data.get('file') or 'Signature=' in res_data.get('file') or 'X-Amz-Signature' in res_data.get('file'):
        print("✅ Presigned URL detected correctly.")
    else:
        print("❌ WARNING: Missing signature in URL.")
else:
    print(upload_resp.text)

print("\nVerifying Objects directly in S3 bucket:")
objects = s3.list_objects_v2(Bucket='learnova-resources')
if 'Contents' in objects:
    for obj in objects['Contents']:
        print(f" -> Found File Key: {obj['Key']}")
else:
    print("❌ No files found in bucket.")

# Clean up
if os.path.exists('test_s3_upload.pdf'):
    os.remove('test_s3_upload.pdf')
