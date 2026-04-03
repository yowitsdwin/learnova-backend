import time
import requests
import os
import json

base_url = 'http://localhost:8000/api'
resp = requests.post(f"{base_url}/auth/login/", json={"email": "admin@cec.edu.ph", "password": "admin1234"})
token = resp.json().get('access')
headers = {'Authorization': f'Bearer {token}'}

print("Testing Structured Browse Query: /api/resources/browse/?ordering=-created_at")
browse_resp = requests.get(f"{base_url}/resources/browse/?ordering=-created_at", headers=headers)

if browse_resp.status_code == 200:
    results = browse_resp.json()
    
    # Assert Pagination structures explicitly
    print("\n--- Pagination Verification ---")
    print(f"Has count: {'count' in results}")
    print(f"Has next: {'next' in results}")
    print(f"Has previous: {'previous' in results}")
    print(f"Has results array: {'results' in results}")
    
    if 'results' in results:
        items = results['results']
        print(f"\n✅ Successfully paginated {len(items)} resources in this current frame.")
        if items:
            print(f"Latest (Mock Result 1): {items[0].get('title')} (Created: {items[0].get('created_at')})")
else:
    print(f"❌ Browse Error: {browse_resp.status_code} - {browse_resp.text}")
