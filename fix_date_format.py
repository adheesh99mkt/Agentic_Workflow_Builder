"""
Quick fix for the date format issue in agent execution.
This script will update the existing agent's SQL query to use the correct date format.
"""

import asyncio
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from backend.database import get_db
from backend.models import Agent

async def fix_agent_sql_date_format():
    """Fix the SQL query in existing agents to use correct date format"""
    
    # Agent ID from the error logs
    agent_id = uuid.UUID('25602c26-27d7-4d87-a6c9-e77b6dd543ef')
    
    async for db in get_db():
        try:
            # Get the agent
            result = await db.execute(select(Agent).where(Agent.id == agent_id))
            agent = result.scalar_one_or_none()
            
            if not agent:
                print(f"Agent {agent_id} not found")
                return
            
            # Get current workflow definition
            workflow_def = agent.workflow_definition
            
            # Fix the SQL query - replace MM/DD/YYYY with YYYY-MM-DD
            if 'sql_query' in workflow_def:
                old_sql = workflow_def['sql_query']
                new_sql = old_sql.replace("MM/DD/YYYY", "YYYY-MM-DD")
                
                if old_sql != new_sql:
                    print("Updating SQL query...")
                    print("Old:", old_sql)
                    print("New:", new_sql)
                    
                    # Update the workflow definition
                    workflow_def['sql_query'] = new_sql
                    agent.workflow_definition = workflow_def
                    
                    await db.commit()
                    print("Agent SQL query updated successfully!")
                else:
                    print("No date format changes needed")
            else:
                print("No sql_query found in workflow definition")
                
        except Exception as e:
            print(f"Error updating agent: {e}")
            await db.rollback()

if __name__ == "__main__":
    asyncio.run(fix_agent_sql_date_format())