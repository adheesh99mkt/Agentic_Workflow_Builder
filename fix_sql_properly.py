import asyncio
import json
from sqlalchemy import text
from backend.database import get_db

async def fix_sql_properly():
    """Fix the SQL query to use the safe_parse_date function"""
    
    async for db in get_db():
        try:
            # Get the current SQL
            agent_id = "25602c26-27d7-4d87-a6c9-e77b6dd543ef"
            result = await db.execute(
                text("SELECT workflow_definition FROM agents WHERE id = :agent_id"),
                {"agent_id": agent_id}
            )
            row = result.fetchone()
            
            if row:
                workflow_def = json.loads(row[0]) if isinstance(row[0], str) else row[0]
                old_sql = workflow_def.get("sql_query", "")
                
                print("Original SQL length:", len(old_sql))
                print("Contains CASE statements:", "CASE WHEN" in old_sql)
                
                # Manual replacement of the complex CASE statements
                # Find and replace the invoice_date CASE statement
                invoice_case_start = old_sql.find("CASE WHEN icap_invoice.invoice_date->>'value' ~")
                if invoice_case_start != -1:
                    # Find the end of this CASE statement (look for END that closes this CASE)
                    end_pos = old_sql.find("END", invoice_case_start)
                    # Make sure we find the right END by counting nested BEGIN/END
                    begin_count = old_sql[invoice_case_start:end_pos].count("BEGIN")
                    end_count = old_sql[invoice_case_start:end_pos].count("END")
                    
                    while end_count < begin_count + 1:
                        end_pos = old_sql.find("END", end_pos + 1)
                        end_count = old_sql[invoice_case_start:end_pos].count("END")
                    
                    # Replace the CASE statement
                    new_sql = old_sql[:invoice_case_start] + "safe_parse_date(icap_invoice.invoice_date->>'value')" + old_sql[end_pos + 3:]
                    
                    # Now find and replace the due_date CASE statement
                    due_case_start = new_sql.find("CASE WHEN icap_invoice.due_date->>'value' ~")
                    if due_case_start != -1:
                        end_pos = new_sql.find("END", due_case_start)
                        begin_count = new_sql[due_case_start:end_pos].count("BEGIN")
                        end_count = new_sql[due_case_start:end_pos].count("END")
                        
                        while end_count < begin_count + 1:
                            end_pos = new_sql.find("END", end_pos + 1)
                            end_count = new_sql[due_case_start:end_pos].count("END")
                        
                        final_sql = new_sql[:due_case_start] + "safe_parse_date(icap_invoice.due_date->>'value')" + new_sql[end_pos + 3:]
                    else:
                        final_sql = new_sql
                else:
                    final_sql = old_sql
                
                print("New SQL length:", len(final_sql))
                print("Contains CASE statements:", "CASE WHEN" in final_sql)
                print("Contains safe_parse_date:", "safe_parse_date" in final_sql)
                
                # Update the agent
                workflow_def["sql_query"] = final_sql
                await db.execute(
                    text("UPDATE agents SET workflow_definition = :workflow_def WHERE id = :agent_id"),
                    {"workflow_def": json.dumps(workflow_def), "agent_id": agent_id}
                )
                await db.commit()
                print("✅ Updated agent SQL successfully")
                
                # Test the function
                print("\n--- Testing safe_parse_date function ---")
                test_result = await db.execute(text("SELECT safe_parse_date('02/17/2023') as result1, safe_parse_date('2023-02-17') as result2, safe_parse_date('invalid') as result3"))
                test_row = test_result.fetchone()
                print(f"MM/DD/YYYY test: {test_row[0]}")
                print(f"YYYY-MM-DD test: {test_row[1]}")
                print(f"Invalid test: {test_row[2]}")
                
        except Exception as e:
            print(f"Error: {e}")
            await db.rollback()

if __name__ == "__main__":
    asyncio.run(fix_sql_properly())