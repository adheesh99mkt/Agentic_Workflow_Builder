import asyncio
import json
from sqlalchemy import text
from backend.database import get_db

async def create_robust_date_function():
    """Create a robust date parsing function in the database"""
    
    async for db in get_db():
        try:
            # Create a custom function that safely parses dates
            create_function_sql = """
            CREATE OR REPLACE FUNCTION safe_parse_date(date_str TEXT)
            RETURNS TIMESTAMP AS $$
            BEGIN
                -- Try MM/DD/YYYY format first
                IF date_str ~ '^\d{1,2}/\d{1,2}/\d{4}$' THEN
                    RETURN TO_TIMESTAMP(date_str, 'MM/DD/YYYY');
                -- Try YYYY-MM-DD format
                ELSIF date_str ~ '^\d{4}-\d{2}-\d{2}$' THEN
                    RETURN TO_TIMESTAMP(date_str, 'YYYY-MM-DD');
                -- Return NULL for unparseable dates
                ELSE
                    RETURN NULL;
                END IF;
            EXCEPTION WHEN OTHERS THEN
                RETURN NULL;
            END;
            $$ LANGUAGE plpgsql;
            """
            
            await db.execute(text(create_function_sql))
            await db.commit()
            print("✅ Created safe_parse_date function")
            
            # Update the agent to use this function
            agent_id = "25602c26-27d7-4d87-a6c9-e77b6dd543ef"
            result = await db.execute(
                text("SELECT workflow_definition FROM agents WHERE id = :agent_id"),
                {"agent_id": agent_id}
            )
            row = result.fetchone()
            
            if row:
                workflow_def = json.loads(row[0]) if isinstance(row[0], str) else row[0]
                old_sql = workflow_def.get("sql_query", "")
                
                # Replace the complex CASE statements with function calls
                new_sql = old_sql.replace(
                    "CASE WHEN icap_invoice.invoice_date->>'value' ~ '^\d{1,2}/\d{1,2}/\d{4}' THEN TO_TIMESTAMP(icap_invoice.invoice_date->>'value', 'MM/DD/YYYY') WHEN icap_invoice.invoice_date->>'value' ~ '^\d{4}-\d{2}-\d{2}' THEN TO_TIMESTAMP(icap_invoice.invoice_date->>'value', 'YYYY-MM-DD') ELSE NULL END",
                    "safe_parse_date(icap_invoice.invoice_date->>'value')"
                )
                new_sql = new_sql.replace(
                    "CASE WHEN icap_invoice.due_date->>'value' ~ '^\d{1,2}/\d{1,2}/\d{4}' THEN TO_TIMESTAMP(icap_invoice.due_date->>'value', 'MM/DD/YYYY') WHEN icap_invoice.due_date->>'value' ~ '^\d{4}-\d{2}-\d{2}' THEN TO_TIMESTAMP(icap_invoice.due_date->>'value', 'YYYY-MM-DD') ELSE NULL END",
                    "safe_parse_date(icap_invoice.due_date->>'value')"
                )
                
                # Update the agent
                workflow_def["sql_query"] = new_sql
                await db.execute(
                    text("UPDATE agents SET workflow_definition = :workflow_def WHERE id = :agent_id"),
                    {"workflow_def": json.dumps(workflow_def), "agent_id": agent_id}
                )
                await db.commit()
                print("✅ Updated agent to use safe_parse_date function")
                print("New SQL Query:")
                print(new_sql[:500] + "..." if len(new_sql) > 500 else new_sql)
                
        except Exception as e:
            print(f"Error: {e}")
            await db.rollback()

if __name__ == "__main__":
    asyncio.run(create_robust_date_function())