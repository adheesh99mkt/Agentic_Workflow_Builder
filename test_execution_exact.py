#!/usr/bin/env python3
"""
Test execution endpoint with exact same request as frontend
"""
import requests
import json

def test_execution_endpoint_exact():
    print("🧪 Testing Execution Endpoint with Exact Request")
    print("=" * 50)
    
    # Get the agent ID
    import psycopg2
    conn = psycopg2.connect(
        host='localhost', 
        port=5432, 
        database='ai_platform', 
        user='platform_admin', 
        password='changeme123'
    )
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id 
        FROM agents 
        WHERE status = 'active' AND engine_type = 'domain'
        ORDER BY created_at DESC 
        LIMIT 1
    """)
    result = cursor.fetchone()
    if not result:
        print("❌ No active domain agents found")
        return
    
    agent_id = result[0]
    print(f"Testing with agent ID: {agent_id}")
    
    cursor.close()
    conn.close()
    
    # Make the exact same request as the frontend would make
    execution_data = {
        "agent_id": str(agent_id)
    }
    
    print(f"Request data: {json.dumps(execution_data, indent=2)}")
    
    try:
        response = requests.post(
            "http://localhost:8000/api/v1/executions/",
            json=execution_data,
            timeout=30
        )
        
        print(f"Status Code: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        if response.content:
            try:
                response_data = response.json()
                print(f"Response Data: {json.dumps(response_data, indent=2)}")
            except:
                print(f"Response Text: {response.text}")
        
        if response.status_code == 201:
            print("✅ SUCCESS: Execution started successfully!")
            return True
        else:
            print(f"❌ FAILED: Status code {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Request failed: {e}")
        return False

if __name__ == "__main__":
    test_execution_endpoint_exact()