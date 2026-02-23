#!/usr/bin/env python3
"""
Test execution endpoint logic directly
"""
import sys
import os
import asyncio
import json

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

try:
    print("1️⃣ Testing imports...")
    from backend.api.studio.executions import execute_agent
    from backend.agents.base import AgentContext, AgentWorkflow
    import psycopg2
    print("✅ Imports successful")
    
    print("2️⃣ Getting agent data...")
    conn = psycopg2.connect(
        host='localhost', 
        port=5432, 
        database='ai_platform', 
        user='platform_admin', 
        password='changeme123'
    )
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, workflow_definition 
        FROM agents 
        WHERE id = '4c573767-89bd-4182-bd0d-33b341d40974'
    """)
    result = cursor.fetchone()
    if result:
        agent_id, workflow_def = result
        print(f"✅ Found agent: {agent_id}")
    else:
        print("❌ Agent not found")
        exit(1)
    
    cursor.close()
    conn.close()
    
    print("3️⃣ Testing workflow creation...")
    workflow = AgentWorkflow(**workflow_def)
    print("✅ Workflow created successfully")
    
    print("4️⃣ Testing context creation...")
    context = AgentContext(
        workspace_id="public-workspace",
        user_id="public-user",
        user_input="",
        schema_metadata={},
        db_config={}
    )
    print("✅ Context created successfully")
    
    print("✅ All setup completed successfully!")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()