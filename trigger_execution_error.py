#!/usr/bin/env python3
"""
Simple script to trigger execution endpoint and capture detailed error
"""
import requests
import json

def trigger_execution_error():
    print("Triggering execution endpoint to capture error...")
    
    execution_data = {
        "agent_id": "4c573767-89bd-4182-bd0d-33b341d40974"
    }
    
    try:
        response = requests.post(
            "http://localhost:8000/api/v1/executions/",
            json=execution_data,
            timeout=30
        )
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
        
    except Exception as e:
        print(f"Request failed: {e}")

if __name__ == "__main__":
    trigger_execution_error()