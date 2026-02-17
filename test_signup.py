import requests
import json

url = "http://localhost:8000/api/v1/administration/onboarding/signup"
headers = {"Content-Type": "application/json"}

data = {
    "first_name": "Test",
    "last_name": "User",
    "email": "test3@example.com",
    "password": "TestPassword123!",
    "workspace_name": "Test Workspace 3",
    "workspace_slug": "test-workspace-3"
}

try:
    response = requests.post(url, headers=headers, json=data)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"Error: {e}")