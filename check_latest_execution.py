import requests
import json

def check_latest_execution():
    response = requests.get('http://localhost:8000/api/v1/executions/')
    executions = response.json()
    latest = executions[0]
    print(f'Latest execution ID: {latest["id"]}')
    print(f'Status: {latest["status"]}')
    print(f'Error: {latest["error_message"]}')

if __name__ == "__main__":
    check_latest_execution()