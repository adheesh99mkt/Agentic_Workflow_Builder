import asyncio
import json
from sqlalchemy import text
from backend.database import get_db

async def check_agent_sql():
    async for db in get_db():
        try:
            result = await db.execute(text("SELECT id, name, workflow_definition FROM agents WHERE name LIKE '%analysis%' LIMIT 1"))
            row = result.fetchone()
            
            if row:
                agent_id, name, workflow_def = row
                print(f'Agent: {name} (ID: {agent_id})')
                
                if isinstance(workflow_def, str):
                    workflow_def = json.loads(workflow_def)
                
                sql_query = workflow_def.get("sql_query", "Not found")
                print(f'SQL Query: {sql_query}')
                
                # Check if it contains the problematic date format
                if "TO_TIMESTAMP" in sql_query and "MM/DD/YYYY" in sql_query:
                    print("✅ Query uses MM/DD/YYYY format")
                elif "TO_TIMESTAMP" in sql_query and "YYYY-MM-DD" in sql_query:
                    print("✅ Query uses YYYY-MM-DD format")
                else:
                    print("⚠️  Query format unclear")
            else:
                print("No analysis agent found")
                
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(check_agent_sql())