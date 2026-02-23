import asyncio
from backend.adapters.postgres import PostgresReader
from backend.adapters.base import DBReaderConfig

async def check_date_formats():
    # Database configuration (from the workspace database config)
    db_config = {
        "host": "icap-dev.cluster-cxrk1hzfixim.us-east-1.rds.amazonaws.com",
        "port": 5432,
        "database": "icap_dev",
        "username": "postgres",
        "password": "Icap#1234",
        "ssl_enabled": True,
        "timeout_seconds": 30
    }
    
    config = DBReaderConfig(**db_config)
    reader = PostgresReader(config)
    
    try:
        await reader.connect()
        print("Connected to database successfully")
        
        # Check sample date values from icap_invoice table
        queries = [
            "SELECT invoice_date->>'value' as date_value, COUNT(*) FROM icap_invoice WHERE invoice_date IS NOT NULL GROUP BY invoice_date->>'value' LIMIT 10",
            "SELECT due_date->>'value' as date_value, COUNT(*) FROM icap_invoice WHERE due_date IS NOT NULL GROUP BY due_date->>'value' LIMIT 10"
        ]
        
        for i, query in enumerate(queries):
            print(f"\nQuery {i+1}: {query}")
            try:
                result = await reader.execute_query(query)
                print("Results:")
                for row in result.rows:
                    print(f"  {row}")
            except Exception as e:
                print(f"Error executing query: {e}")
        
        # Test different date parsing approaches
        print("\nTesting date parsing approaches:")
        test_dates = ["02/17/2023", "2023-02-17"]
        
        for date_str in test_dates:
            print(f"\nTesting date: {date_str}")
            
            # Try different format parsing
            formats = ['MM/DD/YYYY', 'YYYY-MM-DD']
            for fmt in formats:
                test_query = f"SELECT TO_TIMESTAMP('{date_str}', '{fmt}') as parsed_date"
                try:
                    result = await reader.execute_query(test_query)
                    print(f"  Format {fmt}: SUCCESS - {result.rows[0]['parsed_date']}")
                except Exception as e:
                    print(f"  Format {fmt}: FAILED - {e}")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        await reader.disconnect()

if __name__ == "__main__":
    asyncio.run(check_date_formats())