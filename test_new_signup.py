import requests
import json

url = "http://localhost:8000/api/v1/onboarding/signup"
headers = {"Content-Type": "application/json"}

data = {
    "first_name": "John",
    "last_name": "Doe",
    "email": "john.doe@example.com",
    "password": "SecurePass123!",
    "workspace_name": "Acme Corporation",
    "workspace_slug": "acme-corp",
    "desired_role": "consumer_admin"
}

try:
    response = requests.post(url, headers=headers, json=data)
    print(f"Status Code: {response.status_code}")
    if response.status_code == 201:
        print("✅ Signup successful!")
        print(f"Response: {response.json()}")
    else:
        print(f"Response: {response.text}")
except Exception as e:
    print(f"Error: {e}")