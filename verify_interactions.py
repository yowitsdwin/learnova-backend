import time
import requests
import os
import json

base_url = 'http://localhost:8000/api'
resp = requests.post(f"{base_url}/auth/login/", json={"email": "admin@cec.edu.ph", "password": "admin1234"})
token = resp.json().get('access')
headers = {'Authorization': f'Bearer {token}'}

# Get a target resource
res_req = requests.get(f"{base_url}/resources/browse/?ordering=-created_at", headers=headers)
resource_id = res_req.json().get('results')[0].get('id')
print(f"Target Resource ID: {resource_id}")

print("\n--- Testing Ratings ---")
rate_payload = {"score": 4}
rate_req = requests.post(f"{base_url}/resources/{resource_id}/rate/", json=rate_payload, headers=headers)
print(f"Initial Rate (4 Stars): Status {rate_req.status_code}")

rate_payload_2 = {"score": 5}
rate_req_2 = requests.post(f"{base_url}/resources/{resource_id}/rate/", json=rate_payload_2, headers=headers)
print(f"Update Rate (5 Stars): Status {rate_req_2.status_code}")

updated_res = requests.get(f"{base_url}/resources/{resource_id}/", headers=headers)
print(f"Resource Average Rating (Should be 5.0): {updated_res.json().get('average_rating')}")
print(f"Resource Total Ratings (Should be 1): {updated_res.json().get('total_ratings')}")

print("\n--- Testing Threaded Comments ---")
comment_payload = {"text": "This is a base level test comment!"}
comment_req = requests.post(f"{base_url}/resources/{resource_id}/comments/", json=comment_payload, headers=headers)
parent_id = comment_req.json().get('id')
print(f"Base Comment POST: Status {comment_req.status_code}")

reply_payload = {"text": "This is a nested reply!", "parent": parent_id}
reply_req = requests.post(f"{base_url}/resources/{resource_id}/comments/", json=reply_payload, headers=headers)
print(f"Nested Reply POST: Status {reply_req.status_code}")

fetch_comments = requests.get(f"{base_url}/resources/{resource_id}/comments/", headers=headers)
comments = fetch_comments.json()

print(f"Total Base Comments fetched (Should be 1): {len(comments)}")
if len(comments) > 0:
    base = comments[-1]
    replies = base.get('replies', [])
    print(f"Base Comment Text: '{base.get('text')}'")
    print(f"Base Comment Replies Count (Should be 1): {len(replies)}")
    if len(replies) > 0:
         print(f"  -> Nested Reply Text: '{replies[0].get('text')}'")
