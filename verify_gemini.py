import time
import requests
import os

base_url = 'http://localhost:8000/api'

# Login
resp = requests.post(f"{base_url}/auth/login/", json={"email": "admin@cec.edu.ph", "password": "admin1234"})
token = resp.json().get('access')
headers = {'Authorization': f'Bearer {token}'}

# Get subject
subjects_resp = requests.get(f"{base_url}/curriculum/subjects/", headers=headers)
subject_id = subjects_resp.json()[0]['id']

# Create a dense PDF for Gemini to summarize
timestamp = str(time.time())
pdf_text_content = f"Machine learning is a subfield of artificial intelligence. It focuses on building systems that learn ({timestamp})"

pdf_content = b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>\nendobj\n4 0 obj\n<< /Length 212 >>\nstream\nBT\n/F1 12 Tf\n50 700 Td\n(" + pdf_text_content.encode() + b") Tj\n0 -20 Td\n(or improve performance based on the data they consume. Important techniques include supervised) Tj\n0 -20 Td\n(learning, unsupervised learning, and reinforcement learning. Neural networks, representing a mapping) Tj\n0 -20 Td\n(architecture modeled after the human brain, act as deep learning engines pushing boundaries.) Tj\nET\nendstream\nendobj\n5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\nxref\n0 6\n0000000000 65535 f \n0000000009 00000 n \n0000000058 00000 n \n0000000115 00000 n \n0000000244 00000 n \n0000000507 00000 n \ntrailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n595\n%%EOF\n"

with open('test_gemini.pdf', 'wb') as f:
    f.write(pdf_content)

print(f"Uploading Gemini Test document...")
files = {'file': ('test_gemini.pdf', open('test_gemini.pdf', 'rb'), 'application/pdf')}
data = {'title': 'AI Summarization Test', 'description': 'Testing full AI processing stack', 'subject': subject_id}
upload_resp = requests.post(f"{base_url}/resources/upload/", headers=headers, files=files, data=data)

if upload_resp.status_code == 201:
    resource_id = upload_resp.json().get('id')
    print(f"Uploaded Successfully! Resource ID: {resource_id}")
    
    print("Polling extraction and summarization status...")
    for _ in range(15):
        poll_resp = requests.get(f"{base_url}/curriculum/subjects/{subject_id}/resources/", headers=headers)
        if poll_resp.status_code == 200:
            resources = poll_resp.json()
            test_res = next((r for r in resources if r['id'] == resource_id), None)
            
            if test_res:
                status = test_res.get('extraction_status')
                print(f"-> Status: {status}")
                if status == 'COMPLETED':
                    print("\n✅ Task Success!")
                    
                    summary = test_res.get('summary')
                    tags = test_res.get('tags')
                    
                    if summary and tags:
                        print("✨ Summary Generated Successfully:")
                        print(f"\"{summary}\"")
                        print(f"\n🏷️ Tags: {', '.join(tags)}")
                    else:
                        print("⚠️ Extracted text, but Gemini failed to generate Summary/Tags.")
                    break
                elif status == 'FAILED':
                    print("❌ Processing pipeline failed!")
                    break
        time.sleep(3)
else:
    print(f"Failed to upload: {upload_resp.status_code} - {upload_resp.text}")

if os.path.exists('test_gemini.pdf'):
    os.remove('test_gemini.pdf')
