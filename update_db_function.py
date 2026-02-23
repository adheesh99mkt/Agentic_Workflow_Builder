#!/usr/bin/env python3
"""
Simple script to update the safe_parse_date function in the database
"""

import asyncio
import asyncpg

async def update_database_function():
    # Database connection parameters from .env
    host = "icap-dev.cluster-cxrk1hzfixim.us-east-1.rds.amazonaws.com"
    port = 5432
    database = "postgres"
    username = "postgres"
    password = "Icap#1234"
    
    try:
        # Connect to the database
        conn = await asyncpg.connect(
            host=host,
            port=port,
            database=database,
            user=username,
            password=password
        )
        
        print("✅ Connected to database")
        
        # Create or replace the safe_parse_date function
        function_sql = r"""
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
        
        await conn.execute(function_sql)
        print("✅ Updated safe_parse_date function")
        
        # Test the function
        test_query = """
        SELECT 
            safe_parse_date('02/17/2023') as valid_date,
            safe_parse_date('2023-02-17') as valid_date2,
            safe_parse_date('') as empty_string,
            safe_parse_date(NULL) as null_value,
            safe_parse_date('invalid') as invalid_date
        """
        
        result = await conn.fetchrow(test_query)
        print(f"Valid MM/DD/YYYY: {result['valid_date']}")
        print(f"Valid YYYY-MM-DD: {result['valid_date2']}")
        print(f"Empty string: {result['empty_string']}")
        print(f"NULL value: {result['null_value']}")
        print(f"Invalid date: {result['invalid_date']}")
        
        await conn.close()
        print("✅ Database function updated successfully")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    asyncio.run(update_database_function())