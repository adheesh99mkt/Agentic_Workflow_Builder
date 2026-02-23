import asyncio
import json
from sqlalchemy import text
from backend.database import get_db

async def update_sql_with_safe_parse():
    """Manually update SQL to use safe_parse_date function"""
    
    # The corrected SQL query using our safe_parse_date function
    corrected_sql = """SELECT
    DATE_TRUNC('month', safe_parse_date(icap_invoice.invoice_date->>'value')) AS month,
    icap_vendor.name AS vendor_name,
    COUNT(icap_invoice.id) AS total_invoices,
    SUM((icap_invoice.total->>'value')::numeric) AS total_amount,
    AVG(DATE_PART('day',
        safe_parse_date(icap_invoice.due_date->>'value')
        - safe_parse_date(icap_invoice.invoice_date->>'value')
    )) AS average_payment_delay
FROM
    icap_invoice
JOIN
    icap_vendor ON icap_invoice.vendor_id = icap_vendor.id
JOIN
    icap_document ON icap_invoice.document_id = icap_document.id
WHERE
    icap_vendor.active = true
GROUP BY
    1, 2
ORDER BY
    1, 2"""
    
    async for db in get_db():
        try:
            agent_id = "25602c26-27d7-4d87-a6c9-e77b6dd543ef"
            
            # Get current workflow definition
            result = await db.execute(
                text("SELECT workflow_definition FROM agents WHERE id = :agent_id"),
                {"agent_id": agent_id}
            )
            row = result.fetchone()
            
            if row:
                workflow_def = json.loads(row[0]) if isinstance(row[0], str) else row[0]
                
                print("Current SQL preview:")
                current_sql = workflow_def.get("sql_query", "")
                print(current_sql[:200] + "..." if len(current_sql) > 200 else current_sql)
                
                # Update with the corrected SQL
                workflow_def["sql_query"] = corrected_sql
                
                # Update the agent
                await db.execute(
                    text("UPDATE agents SET workflow_definition = :workflow_def WHERE id = :agent_id"),
                    {"workflow_def": json.dumps(workflow_def), "agent_id": agent_id}
                )
                await db.commit()
                print("✅ Updated agent with corrected SQL")
                
                # Test the corrected SQL
                print("\n--- Testing corrected SQL ---")
                # Get database configuration
                ws_result = await db.execute(text("SELECT db_config FROM workspaces WHERE slug = 'platform'"))
                ws_row = ws_result.fetchone()
                
                if ws_row and ws_row[0] and "encrypted" in ws_row[0]:
                    from cryptography.fernet import Fernet
                    import os
                    os.environ['ENCRYPTION_KEY'] = '1lLyxZpEw1ROLxMqoYGjrxUz2f1q56ZAWJcthB0bIxI='
                    cipher = Fernet(os.environ['ENCRYPTION_KEY'].encode())
                    
                    decrypted_bytes = cipher.decrypt(ws_row[0]["encrypted"].encode())
                    db_config = json.loads(decrypted_bytes.decode())
                    
                    # Test connection and query
                    import asyncpg
                    conn = await asyncpg.connect(
                        host=db_config['host'],
                        port=db_config['port'],
                        database=db_config['database'],
                        user=db_config['username'],
                        password=db_config['password'],
                        ssl=db_config.get('ssl_enabled', False)
                    )
                    
                    try:
                        # Test with LIMIT 1 to avoid long execution
                        test_sql = corrected_sql + " LIMIT 1"
                        result = await conn.fetch(test_sql)
                        print(f"✅ Query executed successfully! Found {len(result)} rows")
                        if result:
                            print("Sample row:")
                            for key, value in result[0].items():
                                print(f"  {key}: {value}")
                    except Exception as e:
                        print(f"❌ Query test failed: {e}")
                    finally:
                        await conn.close()
                
        except Exception as e:
            print(f"Error: {e}")
            await db.rollback()

if __name__ == "__main__":
    asyncio.run(update_sql_with_safe_parse())