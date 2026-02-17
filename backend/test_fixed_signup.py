import requests
import json

url = "http://localhost:8000/api/other/fixed-signup"
headers = {"Content-Type": "application/json"}

data = {
    "first_name": "Test",
    "last_name": "User",
    "email": "test@example.com",
    "password": "TestPassword123!",
    "workspace_name": "Test Workspace",
    "workspace_slug": "test-workspace"
}

try:
    response = requests.post(url, headers=headers, json=data)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"Error: {e}")