import asyncio
import json
from sqlalchemy import text
from backend.database import get_db

async def update_agent_sql_flexible():
    agent_id = "25602c26-27d7-4d87-a6c9-e77b6dd543ef"
    
    async for db in get_db():
        try:
            # Get the agent
            result = await db.execute(
                text("SELECT id, name, workflow_definition FROM agents WHERE id = :agent_id"),
                {"agent_id": agent_id}
            )
            row = result.fetchone()
            
            if row:
                agent_id, name, workflow_def = row
                print(f'Agent: {name} (ID: {agent_id})')
                
                if isinstance(workflow_def, str):
                    workflow_def = json.loads(workflow_def)
                
                sql_query = workflow_def.get("sql_query", "Not found")
                print(f'Original SQL Query:\n{sql_query}')
                
                # Update to use flexible date parsing
                if "TO_TIMESTAMP" in sql_query:
                    print("\n--- Updating to flexible date format ---")
                    
                    # Create a more robust date parsing function
                    flexible_date_parse = """
                    CASE 
                        WHEN invoice_date->>'value' ~ '^\\d{1,2}/\\d{1,2}/\\d{4}' THEN 
                            TO_TIMESTAMP(invoice_date->>'value', 'MM/DD/YYYY')
                        WHEN invoice_date->>'value' ~ '^\\d{4}-\\d{2}-\\d{2}' THEN 
                            TO_TIMESTAMP(invoice_date->>'value', 'YYYY-MM-DD')
                        ELSE 
                            NULL
                    END
                    """
                    
                    # Replace the date parsing in the query
                    updated_sql = sql_query
                    
                    # Replace invoice_date parsing
                    if "TO_TIMESTAMP(icap_invoice.invoice_date->>'value', 'YYYY-MM-DD')" in updated_sql:
                        updated_sql = updated_sql.replace(
                            "TO_TIMESTAMP(icap_invoice.invoice_date->>'value', 'YYYY-MM-DD')",
                            flexible_date_parse.replace("invoice_date", "icap_invoice.invoice_date")
                        )
                    
                    # Replace due_date parsing  
                    if "TO_TIMESTAMP(icap_invoice.due_date->>'value', 'YYYY-MM-DD')" in updated_sql:
                        updated_sql = updated_sql.replace(
                            "TO_TIMESTAMP(icap_invoice.due_date->>'value', 'YYYY-MM-DD')",
                            flexible_date_parse.replace("invoice_date", "icap_invoice.due_date")
                        )
                    
                    print(f"Updated SQL:\n{updated_sql}")
                    
                    # Update the agent
                    workflow_def["sql_query"] = updated_sql
                    await db.execute(
                        text("UPDATE agents SET workflow_definition = :workflow_def WHERE id = :agent_id"),
                        {"workflow_def": json.dumps(workflow_def), "agent_id": agent_id}
                    )
                    await db.commit()
                    print("✅ Agent SQL updated successfully!")
                    
                    # Test the updated query
                    print("\n--- Testing updated query ---")
                    await test_updated_query(db, updated_sql)
                else:
                    print("No TO_TIMESTAMP functions found to update")
            else:
                print("Agent not found")
                
        except Exception as e:
            print(f"Error: {e}")
            await db.rollback()

async def test_updated_query(db, sql_query):
    try:
        # Get the Platform workspace DB config
        result = await db.execute(select(Workspace).where(Workspace.slug == "platform"))
        workspace = result.scalar_one_or_none()
        
        if workspace and workspace.db_config and "encrypted" in workspace.db_config:
            from cryptography.fernet import Fernet
            import os
            os.environ['ENCRYPTION_KEY'] = '1lLyxZpEw1ROLxMqoYGjrxUz2f1q56ZAWJcthB0bIxI='
            cipher = Fernet(os.environ['ENCRYPTION_KEY'].encode())
            
            decrypted_bytes = cipher.decrypt(workspace.db_config["encrypted"].encode())
            db_config = json.loads(decrypted_bytes.decode())
            
            # Test connection
            import asyncpg
            conn = await asyncpg.connect(
                host=db_config['host'],
                port=db_config['port'],
                database=db_config['database'],
                user=db_config['username'],
                password=db_config['password'],
                ssl=db_config.get('ssl_enabled', False)
            )
            
            # Test the query with LIMIT 1 to avoid long execution
            test_sql = sql_query + " LIMIT 1"
            try:
                result = await conn.fetch(test_sql)
                print(f"✅ Query executed successfully! Found {len(result)} rows")
                if result:
                    print("Sample row:")
                    for key, value in result[0].items():
                        print(f"  {key}: {value}")
            except Exception as query_error:
                print(f"❌ Query failed: {query_error}")
            
            await conn.close()
    except Exception as e:
        print(f"Error testing query: {e}")

# Import Workspace at the top
from backend.models import Workspace
from sqlalchemy import select

if __name__ == "__main__":
    asyncio.run(update_agent_sql_flexible())