#!/usr/bin/env python3
"""
Test agent execution endpoint
"""
import requests
import json

def test_agent_execution():
    print("🧪 Testing Agent Execution Endpoint")
    print("=" * 40)
    
    # Get the latest agent that was created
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
        SELECT id, name, engine_type 
        FROM agents 
        WHERE status = 'active'
        ORDER BY created_at DESC 
        LIMIT 1
    """)
    agent = cursor.fetchone()
    
    if not agent:
        print("❌ No agents found")
        return
    
    agent_id, name, engine_type = agent
    print(f"Testing execution for agent: {name}")
    print(f"Agent ID: {agent_id}")
    print(f"Engine Type: {engine_type}")
    
    cursor.close()
    conn.close()
    
    # Test execution without authentication (public access)
    print("\n1️⃣ Testing execution without authentication...")
    execution_data = {
        "agent_id": str(agent_id)
    }
    
    try:
        response = requests.post(
            "http://localhost:8000/api/v1/executions/",
            json=execution_data,
            timeout=30
        )
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 201:
            result = response.json()
            print("✅ Execution started successfully!")
            print(f"Execution ID: {result.get('id')}")
            print(f"Status: {result.get('status')}")
            return True
        elif response.status_code == 400:
            print("❌ Bad Request - checking response...")
            try:
                error_data = response.json()
                print(f"Error: {error_data}")
            except:
                print(f"Response text: {response.text}")
            return False
        else:
            print(f"❌ Unexpected status: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Request failed: {e}")
        return False

if __name__ == "__main__":
    test_agent_execution()