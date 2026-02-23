#!/usr/bin/env python3
"""
Test execution endpoint directly without middleware
"""
import asyncio
import psycopg2
from sqlalchemy import select
from sqlalchemy.ext.asyncio import create_async_engine
from backend.database import get_db
from backend.models import Agent, AgentExecution, ExecutionStatus
from backend.agents.base import agent_registry, AgentContext, AgentWorkflow
import uuid
from datetime import datetime

async def test_direct_execution():
    print("🧪 Testing Direct Execution (Bypassing Middleware)")
    print("=" * 50)
    
    # Get the agent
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
    
    cursor.close()
    conn.close()
    
    # Test the execution logic directly
    async for db in get_db():
        try:
            # Get agent from database
            agent_result = await db.execute(
                select(Agent).where(Agent.id == agent_id)
            )
            agent = agent_result.scalar_one_or_none()
            
            if not agent:
                print("❌ Agent not found in database")
                return
            
            print("✅ Agent found in database")
            
            # Create execution record
            execution = AgentExecution(
                id=uuid.uuid4(),
                workspace_id="20f1a24c-7b30-4e66-a95c-6ea9ce2de0eb",
                agent_id=agent.id,
                user_id="7c9809ea-b175-4044-8aac-11d2fcf957a4",
                status=ExecutionStatus.running,
                retry_count=0
            )
            
            db.add(execution)
            await db.commit()
            await db.refresh(execution)
            
            print("✅ Execution record created")
            
            # Execute agent
            context = AgentContext(
                workspace_id="public-workspace",
                user_id="public-user",
                user_input="",
                schema_metadata={},
                db_config={}
            )
            
            workflow = AgentWorkflow(**agent.workflow_definition)
            engine = agent_registry.create_instance(agent.engine_type)
            
            if not engine:
                print(f"❌ Engine {agent.engine_type} not found")
                return
            
            print("✅ Engine created")
            
            result = await engine.execute_agent(workflow, context)
            
            print(f"✅ Execution completed: success={result.success}")
            
            # Update execution record
            if result.success:
                execution.status = ExecutionStatus.completed
                execution.row_count = result.data.get("row_count") if result.data else None
                execution.execution_time_ms = result.data.get("execution_time_ms") if result.data else None
                execution.execution_log = result.execution_log
            else:
                execution.status = ExecutionStatus.failed
                execution.error_message = result.error or "Execution failed"
                execution.execution_log = result.execution_log
            
            execution.completed_at = datetime.utcnow()
            
            await db.commit()
            await db.refresh(execution)
            
            print(f"✅ Execution record updated: {execution.status}")
            
            return True
            
        except Exception as e:
            print(f"❌ Direct execution failed: {e}")
            import traceback
            traceback.print_exc()
            return False

if __name__ == "__main__":
    result = asyncio.run(test_direct_execution())
    if result:
        print("\n🎉 Direct execution test PASSED")
    else:
        print("\n💥 Direct execution test FAILED")