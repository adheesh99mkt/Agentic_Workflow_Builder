import asyncio
import json
from sqlalchemy import text
from backend.database import get_db

async def check_specific_agent():
    agent_id = "25602c26-27d7-4d87-a6c9-e77b6dd543ef"
    
    async for db in get_db():
        try:
            result = await db.execute(text("SELECT id, name, workflow_definition FROM agents WHERE id = %s"), (agent_id,))
            row = result.fetchone()
            
            if row:
                agent_id, name, workflow_def = row
                print(f'Agent: {name} (ID: {agent_id})')
                
                if isinstance(workflow_def, str):
                    workflow_def = json.loads(workflow_def)
                
                sql_query = workflow_def.get("sql_query", "Not found")
                print(f'SQL Query:\n{sql_query}')
                
                # Update to use flexible date parsing
                if "TO_TIMESTAMP" in sql_query:
                    print("\n--- Updating to flexible date format ---")
                    # Replace specific date formats with a more flexible approach
                    updated_sql = sql_query.replace(
                        "TO_TIMESTAMP(icap_invoice.invoice_date->>'value', 'YYYY-MM-DD')",
                        "CASE WHEN icap_invoice.invoice_date->>'value' ~ '^\d{1,2}/\d{1,2}/\d{4}' THEN TO_TIMESTAMP(icap_invoice.invoice_date->>'value', 'MM/DD/YYYY') ELSE TO_TIMESTAMP(icap_invoice.invoice_date->>'value', 'YYYY-MM-DD') END"
                    )
                    updated_sql = updated_sql.replace(
                        "TO_TIMESTAMP(icap_invoice.due_date->>'value', 'YYYY-MM-DD')",
                        "CASE WHEN icap_invoice.due_date->>'value' ~ '^\d{1,2}/\d{1,2}/\d{4}' THEN TO_TIMESTAMP(icap_invoice.due_date->>'value', 'MM/DD/YYYY') ELSE TO_TIMESTAMP(icap_invoice.due_date->>'value', 'YYYY-MM-DD') END"
                    )
                    
                    print(f"Updated SQL:\n{updated_sql}")
                    
                    # Update the agent
                    workflow_def["sql_query"] = updated_sql
                    await db.execute(
                        text("UPDATE agents SET workflow_definition = %s WHERE id = %s"),
                        (json.dumps(workflow_def), agent_id)
                    )
                    await db.commit()
                    print("✅ Agent SQL updated successfully!")
                else:
                    print("No TO_TIMESTAMP functions found to update")
            else:
                print("Agent not found")
                
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(check_specific_agent())