import os
import requests
import boto3

# 1. Connect to LocalStack S3
s3 = boto3.client(
    's3', 
    endpoint_url='http://localhost:4566',
    aws_access_key_id='test-access-key',
    aws_secret_access_key='test-secret-key',
    region_name='us-east-1'
)

# Optional cleanup to start fresh
objects = s3.list_objects_v2(Bucket='learnova-resources')
if 'Contents' in objects:
    for obj in objects['Contents']:
        s3.delete_object(Bucket='learnova-resources', Key=obj['Key'])
print("Cleaned up bucket.")

base_url = 'http://localhost:8000/api'
resp = requests.post(f"{base_url}/auth/login/", json={"email": "admin@cec.edu.ph", "password": "admin1234"})
token = resp.json().get('access')
headers = {'Authorization': f'Bearer {token}'}

subjects_resp = requests.get(f"{base_url}/curriculum/subjects/", headers=headers)
subject_id = subjects_resp.json()[0]['id']

# Create dummy PDF
with open('test_dedupe.pdf', 'wb') as f:
    f.write(b'%PDF-1.4\n% Dummy PDF for Deduplication Testing')

# Upload 1
print("\nUploading First File...")
files1 = {'file': ('test_dedupe.pdf', open('test_dedupe.pdf', 'rb'), 'application/pdf')}
data1 = {'title': 'First Upload', 'description': 'desc 1', 'subject': subject_id}
upload_resp1 = requests.post(f"{base_url}/resources/upload/", headers=headers, files=files1, data=data1)
print("Upload 1 Status:", upload_resp1.status_code)
url1 = upload_resp1.json().get('file').split('?')[0] # remove signature params safely
print("URL 1 Base:", url1)

# Upload 2 (same content, different title)
print("\nUploading Second File (Same Content)...")
files2 = {'file': ('test_dedupe.pdf', open('test_dedupe.pdf', 'rb'), 'application/pdf')}
data2 = {'title': 'Second Upload', 'description': 'desc 2', 'subject': subject_id}
upload_resp2 = requests.post(f"{base_url}/resources/upload/", headers=headers, files=files2, data=data2)
print("Upload 2 Status:", upload_resp2.status_code)
url2 = upload_resp2.json().get('file').split('?')[0]
print("URL 2 Base:", url2)

print("\nValidating URLs Match:", url1 == url2)

# Verify single object in S3
print("\nVerifying Objects in S3 Bucket:")
objects = s3.list_objects_v2(Bucket='learnova-resources')
obj_count = len(objects.get('Contents', []))
print(f"Total objects in bucket: {obj_count}")

if obj_count == 1 and url1 == url2:
    print("✅ Deduplication logic works perfectly! Only 1 file uploaded.")
else:
    print("❌ Deduplication failed.")

# Clean up
if os.path.exists('test_dedupe.pdf'):
    os.remove('test_dedupe.pdf')
