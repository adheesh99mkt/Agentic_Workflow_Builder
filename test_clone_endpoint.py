import requests
import json

# Test with a valid template
url = "http://localhost:8000/api/v1/templates/customer_churn_analysis/clone"
headers = {
    "Authorization": "Bearer your_token_here",  # You'll need to replace this with a valid token
    "Content-Type": "application/json"
}
data = {
    "agent_name": "Test Churn Analysis"
}

response = requests.post(url, headers=headers, json=data)
print(f"Status Code: {response.status_code}")
print(f"Response: {response.text}")