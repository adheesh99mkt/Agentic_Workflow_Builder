import asyncio
import json
from sqlalchemy import text
from backend.database import get_db

async def check_current_sql():
    agent_id = "25602c26-27d7-4d87-a6c9-e77b6dd543ef"
    
    async for db in get_db():
        try:
            result = await db.execute(
                text("SELECT workflow_definition FROM agents WHERE id = :agent_id"),
                {"agent_id": agent_id}
            )
            row = result.fetchone()
            
            if row:
                workflow_def = json.loads(row[0]) if isinstance(row[0], str) else row[0]
                sql_query = workflow_def.get("sql_query", "Not found")
                print("Current SQL Query:")
                print(sql_query)
                
                # Check if it contains our flexible date parsing
                if "CASE WHEN" in sql_query and "TO_TIMESTAMP" in sql_query:
                    print("\n✅ Flexible date parsing is present in the query")
                else:
                    print("\n❌ Flexible date parsing not found")
            else:
                print("Agent not found")
                
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(check_current_sql())