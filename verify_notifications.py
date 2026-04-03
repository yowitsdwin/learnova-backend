import requests
import uuid
import sys

base_url = "http://localhost:8000/api"

def get_token(email, password, role="STUDENT"):
    resp = requests.post(f"{base_url}/auth/login/", json={"email": email, "password": password})
    if resp.status_code == 200:
        return resp.json().get('access')
    else:
        resp = requests.post(f"{base_url}/auth/register/", json={"email": email, "password": password, "role": role})
        return resp.json().get('access')

print("Authenticating Uploader (User A)...")
token_a = get_token("uploader_a@cec.edu.ph", "Pass1234!")
headers_a = {"Authorization": f"Bearer {token_a}"}

print("Authenticating Interactor (User B)...")
token_b = get_token("interactor_b@cec.edu.ph", "Pass1234!")
headers_b = {"Authorization": f"Bearer {token_b}"}

# 1. User A Uploads a Resource
resp = requests.get(f"{base_url}/curriculum/programs/", headers=headers_a)
programs_data = resp.json()
programs_list = programs_data.get('results') if isinstance(programs_data, dict) and 'results' in programs_data else programs_data
program_id = programs_list[0]['id']
resp = requests.get(f"{base_url}/curriculum/programs/{program_id}/subjects/", headers=headers_a)
subjects_data = resp.json()
subjects_list = subjects_data.get('subjects') if isinstance(subjects_data, dict) and 'subjects' in subjects_data else subjects_data
subject_id = subjects_list[0]['id']

print("\n--- User A Uploading Resource ---")
file_content = b"Knowledge for everybody."
files = {'file': ('knowledge.pdf', file_content, 'application/pdf')}
data = {
    'title': f'Knowledge Drop {uuid.uuid4().hex[:6]}',
    'description': 'Helpful educational document.',
    'subject': subject_id
}

res_req = requests.post(f"{base_url}/resources/upload/", headers=headers_a, files=files, data=data)
if res_req.status_code != 201:
    print(f"Failed to upload: {res_req.text}")
    sys.exit(1)

resource_id = res_req.json().get('id')
print(f"Uploaded Resource ID: {resource_id}")

# 2. User B Rates User A's Resource
print("\n--- User B Rating Resource ---")
rate_req = requests.post(f"{base_url}/resources/{resource_id}/rate/", headers=headers_b, json={"score": 5})
print(f"Rated (Expected 201/200): {rate_req.status_code}")

# 3. User B Comments on User A's Resource
print("\n--- User B Commenting on Resource ---")
comment_req = requests.post(f"{base_url}/resources/{resource_id}/comments/", headers=headers_b, json={"text": "Thanks for sharing!"})
print(f"Commented (Expected 201/200): {comment_req.status_code}")

# 4. User A Fetches Notifications
print("\n--- User A Fetching Notifications ---")
notif_req = requests.get(f"{base_url}/notifications/", headers=headers_a)
if notif_req.status_code != 200:
    print(f"Failed to fetch notifications: {notif_req.text}")
    sys.exit(1)

notifications = notif_req.json().get('results')
if len(notifications) < 2:
    print(f"❌ Failed: Expected at least 2 notifications, found {len(notifications)}.")
    sys.exit(1)

print("✅ Found Notifications:")
for n in notifications:
    print(f" - [{n['id']}] {n['actor_email']} {n['verb']} {n['target_model']} (Read: {n['is_read']})")

first_notif_id = notifications[0]['id']

# 5. User A Marks Notification as Read
print("\n--- User A Marking Notification Read ---")
read_req = requests.patch(f"{base_url}/notifications/{first_notif_id}/read/", headers=headers_a)
print(f"Mark Read Status (Expected 200): {read_req.status_code}")

# Verify changes persist
check_req = requests.get(f"{base_url}/notifications/", headers=headers_a)
updated_notifications = check_req.json().get('results')
updated_notif = next((n for n in updated_notifications if n['id'] == first_notif_id), None)

if updated_notif and updated_notif['is_read'] is True:
    print(f"✅ Notification {first_notif_id} successfully marked as READ.")
else:
    print("❌ Failed: Notification read state did not persist appropriately.")
    sys.exit(1)

print("\nIn-App Notification system verified successfully! 🔔")
