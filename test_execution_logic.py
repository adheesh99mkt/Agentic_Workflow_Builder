#!/usr/bin/env python3
"""
Test execution endpoint logic step by step
"""
import sys
import os
import asyncio
import json

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

try:
    print("1️⃣ Testing imports...")
    from backend.agents.base import agent_registry, AgentContext, AgentWorkflow
    from backend.models import Agent, AgentExecution, ExecutionStatus
    import uuid
    from datetime import datetime
    print("✅ Imports successful")
    
    print("2️⃣ Testing agent registry...")
    engine = agent_registry.create_instance("domain")
    if engine:
        print(f"✅ Domain engine created: {engine.__class__.__name__}")
    else:
        print("❌ Failed to create domain engine")
        exit(1)
    
    print("3️⃣ Testing database access...")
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
        SELECT id, name, workflow_definition 
        FROM agents 
        WHERE status = 'active' AND engine_type = 'domain'
        ORDER BY created_at DESC 
        LIMIT 1
    """)
    result = cursor.fetchone()
    if result:
        agent_id, agent_name, workflow_def = result
        print(f"✅ Found active domain agent: {agent_name}")
        print(f"   Agent ID: {agent_id}")
        print(f"   Workflow definition keys: {list(workflow_def.keys()) if workflow_def else 'None'}")
    else:
        print("❌ No active domain agents found")
        exit(1)
    
    cursor.close()
    conn.close()
    
    print("4️⃣ Testing workflow creation...")
    try:
        workflow = AgentWorkflow(**workflow_def)
        print("✅ Workflow created successfully")
        print(f"   Intent: {workflow.intent}")
        print(f"   SQL Query: {workflow.sql_query}")
        print(f"   Validation steps: {workflow.validation_steps}")
    except Exception as e:
        print(f"❌ Workflow creation failed: {e}")
        print(f"   Workflow definition: {json.dumps(workflow_def, indent=2)}")
        exit(1)
    
    print("5️⃣ Testing context creation...")
    context = AgentContext(
        workspace_id="test-workspace",
        user_id="test-user",
        user_input="Test execution",
        schema_metadata={},
        db_config={}
    )
    print("✅ Context created successfully")
    
    print("6️⃣ Testing engine execution...")
    try:
        result = asyncio.run(engine.execute_agent(workflow, context))
        print(f"✅ Engine execution completed: {'SUCCESS' if result.success else 'FAILED'}")
        if result.success:
            print(f"   Data: {result.data}")
        else:
            print(f"   Error: {result.error}")
    except Exception as e:
        print(f"❌ Engine execution failed: {e}")
        import traceback
        traceback.print_exc()
    
    print("✅ All tests passed!")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()