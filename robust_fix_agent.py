import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from backend.database import get_db
from backend.models import Agent
import uuid
import json

async def fix_agent_sql_query():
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
            current_sql = workflow_def.get('sql_query', '')
            print("Current SQL query:")
            print(current_sql)
            print()
            
            # Replace date format
            if 'MM/DD/YYYY' in current_sql:
                new_sql = current_sql.replace('MM/DD/YYYY', 'YYYY-MM-DD')
                print("New SQL query:")
                print(new_sql)
                print()
                
                # Update the workflow definition
                workflow_def['sql_query'] = new_sql
                agent.workflow_definition = workflow_def
                
                # Force the update explicitly
                stmt = update(Agent).where(Agent.id == agent_id).values(
                    workflow_definition=workflow_def
                )
                await db.execute(stmt)
                await db.commit()
                
                print("Agent SQL query updated successfully!")
                print("Verification - checking if update was saved:")
                
                # Verify the update was saved
                result = await db.execute(select(Agent).where(Agent.id == agent_id))
                updated_agent = result.scalar_one_or_none()
                updated_sql = updated_agent.workflow_definition.get('sql_query', '')
                if 'YYYY-MM-DD' in updated_sql:
                    print("✓ Update verified successfully!")
                else:
                    print("✗ Update verification failed!")
                    
            else:
                print("SQL query already uses correct date format")
                
        except Exception as e:
            print(f"Error: {e}")
            await db.rollback()

if __name__ == "__main__":
    asyncio.run(fix_agent_sql_query())