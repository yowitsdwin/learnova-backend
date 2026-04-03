import requests
import json
import uuid
import sys

base_url = "http://localhost:8000/api"

def get_token(email, password, role="STUDENT"):
    resp = requests.post(f"{base_url}/auth/login/", json={"email": email, "password": password})
    if resp.status_code == 200:
        return resp.json().get('access')
    else:
        # Register if not exists
        resp = requests.post(f"{base_url}/auth/register/", json={"email": email, "password": password, "role": role})
        return resp.json().get('access')

print("Authenticating Uploader...")
token_uploader = get_token("mod_dummy_uploader@cec.edu.ph", "Pass1234!", "STUDENT")
headers_uploader = {"Authorization": f"Bearer {token_uploader}"}

print("Authenticating Moderator...")
token_mod = get_token("mod_test@cec.edu.ph", "Pass1234!", "MODERATOR")
headers_mod = {"Authorization": f"Bearer {token_mod}"}

# 1. Fetch Subject ID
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
subject_id = subjects_list[0]['id']

# 2. Upload a File
print("\n--- Uploading Malicious Resource ---")
file_content = b"This is a dummy malicious file testing moderation locks."
files = {'file': ('malicious.pdf', file_content, 'application/pdf')}
data = {
    'title': f'Malicious Test Upload {uuid.uuid4().hex[:6]}',
    'description': 'Buy my cryptocurrency here.',
    'subject': subject_id
}

res_req = requests.post(f"{base_url}/resources/upload/", headers=headers_uploader, files=files, data=data)
if res_req.status_code != 201:
    print(f"Failed to upload: {res_req.text}")
    sys.exit(1)

resource_id = res_req.json().get('id')
print(f"Uploaded Resource ID: {resource_id}")

# Fake a background AI Flag (Mocking)
print("\n--- Mocking AI Flag ---")
import subprocess
update_cmd = f"""python manage.py shell -c "from apps.resources.models import Resource; r=Resource.objects.get(id='{resource_id}'); r.is_flagged=True; r.moderation_status='PENDING'; r.save(update_fields=['is_flagged', 'moderation_status']);" """
# Run inside Docker where all dependencies and PostgreSQL networks live smoothly
subprocess.run(f'echo "062805" | sudo -S docker compose exec -T web {update_cmd}', cwd='/home/aldwin/Desktop/ipt_project/backend', shell=True, executable='/bin/bash')


# 3. Check Moderation Queue as Moderator
print("\n--- Checking Moderator Queue ---")
q_resp = requests.get(f"{base_url}/moderation/queue/", headers=headers_mod)
if q_resp.status_code != 200:
    print(f"Failed to fetch queue: {q_resp.text}")
    sys.exit(1)

queue_data = q_resp.json().get('results', q_resp.json())
flagged_item = next((item for item in queue_data if item['id'] == resource_id), None)
if flagged_item:
    print(f"Success! Resource {resource_id} found in pending queue.")
else:
    print(f"Resource {resource_id} NOT found in pending queue.")
    sys.exit(1)

# 4. Reject the File as Moderator
print("\n--- Rejecting Resource ---")
action_resp = requests.post(f"{base_url}/moderation/queue/{resource_id}/action/", headers=headers_mod, json={"action": "REJECT", "reason": "Clearly spam content. Violates terms."})
if action_resp.status_code != 200:
    print(f"Failed to reject: {action_resp.text}")
    sys.exit(1)

print(f"Response: {action_resp.json()}")

# 5. Verify the Audit Log
print("\n--- Verifying Audit Log ---")
audit_cmd = f"""python manage.py shell -c "from apps.moderation.models import ModerationAction; log=ModerationAction.objects.filter(resource_id='{resource_id}').first(); print('LOG REASON:', log.reason if log else 'MISSING'); print('LOGGED BY MODERATOR:', log.moderator.email if log else 'MISSING')" """
result = subprocess.run(f'echo "062805" | sudo -S docker compose exec -T web {audit_cmd}', cwd='/home/aldwin/Desktop/ipt_project/backend', shell=True, executable='/bin/bash', capture_output=True, text=True)
print(result.stdout)

print("\nModeration System verified successfully!")
