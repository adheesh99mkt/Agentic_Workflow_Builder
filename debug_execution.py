#!/usr/bin/env python3
"""
Debug execution endpoint step by step
"""
import asyncio
import psycopg2
from sqlalchemy import select
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from backend.models import Agent, AgentExecution, ExecutionStatus
from backend.agents.base import agent_registry, AgentContext, AgentWorkflow
import uuid
from datetime import datetime
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def debug_execution():
    print("🔍 Debugging Execution Endpoint")
    print("=" * 50)
    
    # Get the agent ID
    conn = psycopg2.connect(
        host='localhost', 
        port=5432, 
        database='ai_platform', 
        user='platform_admin', 
        password='changeme123'
    )
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, workflow_definition, engine_type
        FROM agents 
        WHERE status = 'active' AND engine_type = 'domain'
        ORDER BY created_at DESC 
        LIMIT 1
    """)
    result = cursor.fetchone()
    
    if not result:
        print("❌ No active domain agents found")
        return
    
    agent_id, workflow_definition, engine_type = result
    print(f"Found agent: {agent_id}")
    print(f"Engine type: {engine_type}")
    print(f"Workflow definition: {workflow_definition}")
    
    cursor.close()
    conn.close()
    
    # Test creating the workflow
    try:
        print("\n🧪 Testing workflow creation...")
        workflow = AgentWorkflow(**workflow_definition)
        print(f"✅ Workflow created successfully")
        print(f"Workflow metadata: {workflow.metadata}")
        print(f"Workflow validation steps: {workflow.validation_steps}")
    except Exception as e:
        print(f"❌ Workflow creation failed: {e}")
        return
    
    # Test creating engine
    try:
        print("\n🔧 Testing engine creation...")
        engine = agent_registry.create_instance(engine_type)
        if not engine:
            print(f"❌ Engine {engine_type} not found in registry")
            return
        print(f"✅ Engine created successfully: {engine}")
    except Exception as e:
        print(f"❌ Engine creation failed: {e}")
        return
    
    # Test context creation
    try:
        print("\n📋 Testing context creation...")
        context = AgentContext(
            workspace_id="public-workspace",
            user_id="public-user",
            user_input="",
            schema_metadata={},
            db_config={}
        )
        print(f"✅ Context created successfully")
    except Exception as e:
        print(f"❌ Context creation failed: {e}")
        return
    
    # Test engine execution
    try:
        print("\n🚀 Testing engine execution...")
        result = await engine.execute_agent(workflow, context)
        print(f"✅ Engine execution completed")
        print(f"Success: {result.success}")
        print(f"Data: {result.data}")
        print(f"Error: {result.error}")
    except Exception as e:
        print(f"❌ Engine execution failed: {e}")
        import traceback
        traceback.print_exc()
        return

if __name__ == "__main__":
    asyncio.run(debug_execution())