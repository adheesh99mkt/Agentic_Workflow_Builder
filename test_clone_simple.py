import requests
import json

# Test the clone endpoint with the new template
url = "http://localhost:8000/api/v1/templates/data-analysis-basic/clone"
headers = {
    "Authorization": "Bearer test_token",  # This will fail authentication but we can see if the template is found
    "Content-Type": "application/json"
}
data = {
    "agent_name": "Test Basic Analysis"
}

try:
    response = requests.post(url, headers=headers, json=data)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"Request failed: {e}")