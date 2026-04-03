import time
import requests
import os

base_url = 'http://localhost:8000/api'
resp = requests.post(f"{base_url}/auth/login/", json={"email": "admin@cec.edu.ph", "password": "admin1234"})
token = resp.json().get('access')
headers = {'Authorization': f'Bearer {token}'}

subjects_resp = requests.get(f"{base_url}/curriculum/subjects/", headers=headers)
subject_id = subjects_resp.json()[0]['id']

# Minimal completely valid PDF containing "Hello World from PDF Extraction Test"
pdf_content = b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>\nendobj\n4 0 obj\n<< /Length 54 >>\nstream\nBT\n/F1 24 Tf\n100 700 Td\n(Hello World from PDF Extraction Test!) Tj\nET\nendstream\nendobj\n5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\nxref\n0 6\n0000000000 65535 f \n0000000009 00000 n \n0000000058 00000 n \n0000000115 00000 n \n0000000244 00000 n \n0000000349 00000 n \ntrailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n437\n%%EOF\n"

with open('test_extract.pdf', 'wb') as f:
    f.write(pdf_content)

print(f"Uploading Extractor Test PDF...")
files = {'file': ('test_extract.pdf', open('test_extract.pdf', 'rb'), 'application/pdf')}
data = {'title': 'AI Extraction Test', 'description': 'Testing async text extraction', 'subject': subject_id}
upload_resp = requests.post(f"{base_url}/resources/upload/", headers=headers, files=files, data=data)

if upload_resp.status_code == 201:
    resource_id = upload_resp.json().get('id')
    print(f"Uploaded Successfully! Resource ID: {resource_id}")
    
    print("Polling extraction status...")
    for _ in range(15):
        poll_resp = requests.get(f"{base_url}/curriculum/subjects/{subject_id}/resources/", headers=headers)
        if poll_resp.status_code == 200:
            resources = poll_resp.json()
            test_res = next((r for r in resources if r['id'] == resource_id), None)
            
            if test_res:
                status = test_res.get('extraction_status')
                print(f"-> Status: {status}")
                if status == 'COMPLETED':
                    print("\n✅ Extraction Success!")
                    print(f"Extracted Text: \"{test_res.get('extracted_text')}\"")
                    break
                elif status == 'FAILED':
                    print("❌ Extraction Failed!")
                    break
        time.sleep(2)
else:
    print(f"Failed to upload: {upload_resp.status_code} - {upload_resp.text}")

if os.path.exists('test_extract.pdf'):
    os.remove('test_extract.pdf')
