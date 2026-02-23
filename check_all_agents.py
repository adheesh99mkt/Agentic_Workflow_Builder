import asyncio
import json
from sqlalchemy import text
from backend.database import get_db

async def check_all_agents():
    async for db in get_db():
        try:
            result = await db.execute(text("SELECT id, name, workflow_definition FROM agents"))
            rows = result.fetchall()
            
            print(f"Found {len(rows)} agents:")
            for row in rows:
                agent_id, name, workflow_def = row
                print(f"\nAgent: {name} (ID: {agent_id})")
                
                if isinstance(workflow_def, str):
                    try:
                        workflow_def = json.loads(workflow_def)
                    except:
                        print("  Workflow definition is not valid JSON")
                        continue
                
                if isinstance(workflow_def, dict):
                    sql_query = workflow_def.get("sql_query", "Not found")
                    if sql_query != "Not found":
                        print(f"  SQL Query present: {'Yes' if sql_query else 'No'}")
                        if "TO_TIMESTAMP" in sql_query:
                            print("  Contains TO_TIMESTAMP function")
                        if "MM/DD/YYYY" in sql_query:
                            print("  Uses MM/DD/YYYY format")
                        if "YYYY-MM-DD" in sql_query:
                            print("  Uses YYYY-MM-DD format")
                    else:
                        print("  No SQL query found")
                else:
                    print("  Invalid workflow definition format")
                
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(check_all_agents())