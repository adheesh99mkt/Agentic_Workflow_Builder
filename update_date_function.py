import asyncio
import json
from sqlalchemy import text
from backend.database import get_db

async def update_safe_parse_date_function():
    """Update the safe_parse_date function to handle empty strings"""
    
    async for db in get_db():
        try:
            # Update the function to handle empty strings
            update_function_sql = r"""
            CREATE OR REPLACE FUNCTION safe_parse_date(date_str TEXT)
            RETURNS TIMESTAMP AS $$
            BEGIN
                -- Handle NULL or empty strings
                IF date_str IS NULL OR TRIM(date_str) = '' THEN
                    RETURN NULL;
                END IF;
                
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
            
            await db.execute(text(update_function_sql))
            await db.commit()
            print("✅ Updated safe_parse_date function to handle empty strings")
            
            # Test the updated function
            print("\n--- Testing updated function ---")
            test_result = await db.execute(text("""
                SELECT 
                    safe_parse_date('02/17/2023') as valid_date,
                    safe_parse_date('2023-02-17') as valid_date2,
                    safe_parse_date('') as empty_string,
                    safe_parse_date(NULL) as null_value,
                    safe_parse_date('invalid') as invalid_date
            """))
            test_row = test_result.fetchone()
            print(f"Valid MM/DD/YYYY: {test_row[0]}")
            print(f"Valid YYYY-MM-DD: {test_row[1]}")
            print(f"Empty string: {test_row[2]}")
            print(f"NULL value: {test_row[3]}")
            print(f"Invalid date: {test_row[4]}")
            
        except Exception as e:
            print(f"Error: {e}")
            await db.rollback()

if __name__ == "__main__":
    asyncio.run(update_safe_parse_date_function())