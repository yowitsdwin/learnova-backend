import time
import requests
import os
import json

base_url = 'http://localhost:8000/api'
resp = requests.post(f"{base_url}/auth/login/", json={"email": "admin@cec.edu.ph", "password": "admin1234"})
token = resp.json().get('access')
headers = {'Authorization': f'Bearer {token}'}

# Searching for mock testing context mapped natively onto Gemini 768-D zero float testing vector
print("Sending search query 'machine learning conceptual boundaries'")
search_query = 'machine learning conceptual boundaries'
search_resp = requests.get(f"{base_url}/resources/search/?query={search_query}", headers=headers)

if search_resp.status_code == 200:
    results = search_resp.json()
    if isinstance(results, dict) and 'results' in results:
        items = results['results']
    else:
        items = results
        
    print(f"✅ Found {len(items)} matching resources.")
    for idx, item in enumerate(items):
        title = item.get('title')
        print(f"Result {idx+1}: {title} (ID: {item.get('id')})")
        # Ensure our generated embedding array isn't dumped into the actual list UI
        
else:
    print(f"❌ Search Error: {search_resp.status_code} - {search_resp.text}")
