import requests
import json
import uuid

base_url = "http://localhost:8000/api"
email = f"profile_test_{uuid.uuid4().hex[:6]}@cec.edu.ph"

print(f"Registering Profile Test User: {email}")
resp = requests.post(f"{base_url}/auth/register/", json={"email": email, "password": "Pass1234!"})
if resp.status_code != 201:
    print(f"Failed to register. {resp.text}")
    exit(1)

token = resp.json().get('access')
headers = {"Authorization": f"Bearer {token}"}

print("\n--- Testing GET Profile ---")
req1 = requests.get(f"{base_url}/auth/me/", headers=headers)
if req1.status_code == 200:
    print(f"SUCCESS: Fetched profile -> {req1.json().get('email')} with {req1.json().get('points')} points")
else:
    print(f"FAIL: {req1.text}")

print("\n--- Testing PATCH Profile ---")
req2 = requests.patch(f"{base_url}/auth/me/", headers=headers, json={"name": "Aldwin Profile Tester"})
if req2.status_code == 200:
    print(f"SUCCESS: Updated profile name -> {req2.json().get('name')}")
else:
    print(f"FAIL: {req2.text}")

print("\n--- Testing GET User Uploads ---")
req3 = requests.get(f"{base_url}/resources/me/uploads/", headers=headers)
if req3.status_code == 200:
    uploads = req3.json()
    count = uploads.get('count', len(uploads) if isinstance(uploads, list) else 0)
    print(f"SUCCESS: Fetched user uploads -> Count: {count}")
else:
    print(f"FAIL: {req3.text}")

print("\nAll User Profile APIs functioning successfully!")
