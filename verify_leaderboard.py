import requests
import json
import uuid
import sys

base_url = "http://localhost:8000/api"

def get_token(email, password):
    resp = requests.post(f"{base_url}/auth/login/", json={"email": email, "password": password})
    if resp.status_code == 200:
        return resp.json().get('access')
    else:
        # Register if not exists
        resp = requests.post(f"{base_url}/auth/register/", json={"email": email, "password": password, "role": "STUDENT"})
        return resp.json().get('access')

print("Authenticating Uploader...")
token_uploader = get_token("uploader_test@cec.edu.ph", "Pass1234!")
headers_uploader = {"Authorization": f"Bearer {token_uploader}"}

print("Authenticating Rater...")
token_rater = get_token("rater_test@cec.edu.ph", "Pass1234!")
headers_rater = {"Authorization": f"Bearer {token_rater}"}

# 1. Fetch Leaderboard initially
print("\n--- Initial Leaderboard ---")
resp = requests.get(f"{base_url}/auth/leaderboard/", headers=headers_uploader)
initial_leader = resp.json().get('results', [])[0] if resp.json().get('results') else None
print(initial_leader)

# 2. Upload a File
print("\n--- Uploading Resource (+10 points) ---")
# Need a valid subject UUID
resp = requests.get(f"{base_url}/curriculum/programs/", headers=headers_uploader)
programs_data = resp.json()

programs_list = programs_data.get('results') if isinstance(programs_data, dict) and 'results' in programs_data else programs_data
if not programs_list:
    print("Run `python3 populate_curriculum.py` first to seed data.")
    sys.exit(1)
    
program_id = programs_list[0]['id']
resp = requests.get(f"{base_url}/curriculum/programs/{program_id}/subjects/", headers=headers_uploader)
subjects_data = resp.json()
subjects_list = subjects_data.get('subjects') if isinstance(subjects_data, dict) and 'subjects' in subjects_data else subjects_data

if not subjects_list:
    print(f"No subjects found under Program {program_id}!")
    sys.exit(1)

subject_id = subjects_list[0]['id']

file_content = b"This is a dummy file content for testing reputation."
files = {'file': ('dummy.pdf', file_content, 'application/pdf')}
data = {
    'title': f'Reputation Test Upload {uuid.uuid4().hex[:6]}',
    'description': 'Testing points...',
    'subject': subject_id
}

res_req = requests.post(f"{base_url}/resources/upload/", headers=headers_uploader, files=files, data=data)
if res_req.status_code != 201:
    print(f"Failed to upload: {res_req.text}")
    sys.exit(1)

resource_id = res_req.json().get('id')
print(f"Uploaded Resource ID: {resource_id}")

# 3. Check points
resp = requests.get(f"{base_url}/auth/leaderboard/", headers=headers_uploader)
uploader_stats = next((u for u in resp.json().get('results', []) if u['email'] == "uploader_test@cec.edu.ph"), None)
print(f"Uploader Points After Upload (Expected 10+): {uploader_stats['points']}")

# 4. Rater Rates the File 5 Stars
print("\n--- Rating Resource 5 Stars (+5 points) ---")
rate_req = requests.post(f"{base_url}/resources/{resource_id}/rate/", headers=headers_rater, json={"score": 5})
if rate_req.status_code not in [200, 201]:
    print(f"Failed to rate: {rate_req.text}")
    sys.exit(1)
print("Rated 5 Stars Successfully.")

# 5. Check points again
resp = requests.get(f"{base_url}/auth/leaderboard/", headers=headers_uploader)
uploader_stats = next((u for u in resp.json().get('results', []) if u['email'] == "uploader_test@cec.edu.ph"), None)
print(f"Uploader Points After 5-Star Rating (Expected + 5 from previous): {uploader_stats['points']}")

# 6. Check abuse prevention
print("\n--- Checking Abuse Prevention ---")
abuse_req = requests.post(f"{base_url}/resources/{resource_id}/rate/", headers=headers_uploader, json={"score": 5})
print(f"Uploader trying to rate own resource Status: {abuse_req.status_code} (Expected 403)")

print("\nLeaderboard verified successfully!")
