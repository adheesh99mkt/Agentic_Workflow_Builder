import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from backend.database import get_db
from backend.models import Agent
import uuid

async def check_and_fix_agent():
    agent_id = uuid.UUID('25602c26-27d7-4d87-a6c9-e77b6dd543ef')
    
    async for db in get_db():
        try:
            # Get the agent
            result = await db.execute(select(Agent).where(Agent.id == agent_id))
            agent = result.scalar_one_or_none()
            
            if not agent:
                print(f"Agent {agent_id} not found")
                return
            
            # Check current SQL query
            workflow_def = agent.workflow_definition
            current_sql = workflow_def.get('sql_query', '')
            print("Current SQL query:")
            print(current_sql)
            print()
            
            # Check if it contains the old date format
            if 'MM/DD/YYYY' in current_sql:
                print("Found old date format MM/DD/YYYY, updating to YYYY-MM-DD...")
                new_sql = current_sql.replace('MM/DD/YYYY', 'YYYY-MM-DD')
                print("New SQL query:")
                print(new_sql)
                
                # Update the workflow definition
                workflow_def['sql_query'] = new_sql
                agent.workflow_definition = workflow_def
                
                await db.commit()
                print("Agent SQL query updated successfully!")
            else:
                print("SQL query already uses correct date format")
                
        except Exception as e:
            print(f"Error: {e}")
            await db.rollback()

if __name__ == "__main__":
    asyncio.run(check_and_fix_agent())