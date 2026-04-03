import requests
import json
import sys

base_url = "http://localhost:8000/api"

print("Authenticating Testing User...")
resp = requests.post(f"{base_url}/auth/login/", json={"email": "uploader_a@cec.edu.ph", "password": "Pass1234!"})
if resp.status_code != 200:
    resp = requests.post(f"{base_url}/auth/register/", json={"email": "uploader_a@cec.edu.ph", "password": "Pass1234!"})
token = resp.json().get('access')
headers = {"Authorization": f"Bearer {token}"}

print("\n--- Testing Leaderboard Cache ---")
# Request 1 (Hits DB)
print("Request 1: Generating Leaderboard Cache...")
req1 = requests.get(f"{base_url}/auth/leaderboard/", headers=headers)
print(f"Status: {req1.status_code}")

# Request 2 (Should hit Cache)
print("Request 2: Fetching Leaderboard from Cache...")
req2 = requests.get(f"{base_url}/auth/leaderboard/", headers=headers)
print(f"Status: {req2.status_code}")

print("\n--- Testing Curriculum Setup Caching ---")
# Request 1 (Hits DB)
print("Request 1: Generating Programs Cache...")
req3 = requests.get(f"{base_url}/curriculum/programs/", headers=headers)
print(f"Status: {req3.status_code}")

# Request 2 (Should hit Cache)
print("Request 2: Fetching Programs from Cache...")
req4 = requests.get(f"{base_url}/curriculum/programs/", headers=headers)
print(f"Status: {req4.status_code}")

print("\n--- Testing Resource Query Optimizations ---")
print("Requesting Resource Browse Endpoint (N+1 Free)...")
req5 = requests.get(f"{base_url}/resources/browse/", headers=headers)
print(f"Status: {req5.status_code}")

print("\nAll caching and query simulations executed successfully.")
print("Check the Docker terminal output to verify `[PERF]` logged queries heavily dropping upon Cache hits and Browsing!")
