import asyncio
import asyncpg
import json
import os
from cryptography.fernet import Fernet
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from backend.database import get_db
from backend.models import Workspace

# Set the encryption key from environment
os.environ['ENCRYPTION_KEY'] = '1lLyxZpEw1ROLxMqoYGjrxUz2f1q56ZAWJcthB0bIxI='

async def test_db_connection():
    # Create Fernet cipher
    encryption_key = os.environ.get('ENCRYPTION_KEY')
    if not encryption_key:
        print("ENCRYPTION_KEY not found in environment")
        return
    
    cipher = Fernet(encryption_key.encode())
    
    async for db in get_db():
        try:
            # Get the Platform workspace
            result = await db.execute(select(Workspace).where(Workspace.slug == "platform"))
            workspace = result.scalar_one_or_none()
            
            if not workspace:
                print("❌ Platform workspace not found")
                return
            
            print(f'Workspace: {workspace.name}')
            
            if workspace.db_config and "encrypted" in workspace.db_config:
                encrypted_data = workspace.db_config["encrypted"]
                print(f'Encrypted data length: {len(encrypted_data)}')
                
                try:
                    # Decrypt the data
                    decrypted_bytes = cipher.decrypt(encrypted_data.encode())
                    json_str = decrypted_bytes.decode()
                    decrypted_config = json.loads(json_str)
                    
                    print(f'Decrypted DB Config:')
                    for key, value in decrypted_config.items():
                        if key == "password":
                            print(f'  {key}: {"*" * len(str(value))}')
                        else:
                            print(f'  {key}: {value}')
                    
                    # Test connection directly
                    print("\n--- Testing Connection ---")
                    await test_connection_direct(decrypted_config)
                    
                except Exception as e:
                    print(f"Error decrypting: {e}")
            else:
                print("No encrypted db_config found")
                
        except Exception as e:
            print(f"Error: {e}")

async def test_connection_direct(config):
    try:
        print("Attempting to connect to database...")
        # Test connection with the decrypted config
        conn = await asyncpg.connect(
            host=config['host'],
            port=config['port'],
            database=config['database'],
            user=config['username'],
            password=config['password'],
            ssl=config.get('ssl_enabled', False)
        )
        print("✅ Connection successful!")
        
        # Test a simple query to check date formats
        print("\n--- Checking Date Formats ---")
        result = await conn.fetch("SELECT invoice_date FROM icap_invoice LIMIT 5")
        print("Sample invoice dates:")
        for i, row in enumerate(result):
            print(f"  {i+1}. {row['invoice_date']} (type: {type(row['invoice_date'])})")
        
        # Test the actual query from the analysis agent
        print("\n--- Testing Analysis Agent Query ---")
        query = """
        SELECT
            DATE_TRUNC('month', TO_TIMESTAMP(icap_invoice.invoice_date->>'value', 'YYYY-MM-DD')) AS month,
            icap_vendor.name AS vendor_name,
            COUNT(icap_invoice.id) AS total_invoices,
            SUM((icap_invoice.total->>'value')::numeric) AS total_amount,
            AVG(DATE_PART('day',
                TO_TIMESTAMP(icap_invoice.due_date->>'value', 'YYYY-MM-DD')
                - TO_TIMESTAMP(icap_invoice.invoice_date->>'value', 'YYYY-MM-DD')
            )) AS average_payment_delay
        FROM icap_invoice
        JOIN icap_vendor ON icap_invoice.vendor_id = icap_vendor.id
        WHERE icap_invoice.invoice_date IS NOT NULL
        GROUP BY month, icap_vendor.name
        ORDER BY month DESC, total_amount DESC
        LIMIT 10
        """
        
        try:
            result = await conn.fetch(query)
            print(f"✅ Query executed successfully! Found {len(result)} rows")
            if result:
                print("First row sample:")
                for key, value in result[0].items():
                    print(f"  {key}: {value}")
        except Exception as query_error:
            print(f"❌ Query failed: {query_error}")
            # Let's try with MM/DD/YYYY format
            print("\n--- Trying MM/DD/YYYY format ---")
            query2 = """
            SELECT
                DATE_TRUNC('month', TO_TIMESTAMP(icap_invoice.invoice_date->>'value', 'MM/DD/YYYY')) AS month,
                icap_vendor.name AS vendor_name,
                COUNT(icap_invoice.id) AS total_invoices,
                SUM((icap_invoice.total->>'value')::numeric) AS total_amount,
                AVG(DATE_PART('day',
                    TO_TIMESTAMP(icap_invoice.due_date->>'value', 'MM/DD/YYYY')
                    - TO_TIMESTAMP(icap_invoice.invoice_date->>'value', 'MM/DD/YYYY')
                )) AS average_payment_delay
            FROM icap_invoice
            JOIN icap_vendor ON icap_invoice.vendor_id = icap_vendor.id
            WHERE icap_invoice.invoice_date IS NOT NULL
            GROUP BY month, icap_vendor.name
            ORDER BY month DESC, total_amount DESC
            LIMIT 10
            """
            try:
                result2 = await conn.fetch(query2)
                print(f"✅ MM/DD/YYYY query worked! Found {len(result2)} rows")
                if result2:
                    print("First row sample:")
                    for key, value in result2[0].items():
                        print(f"  {key}: {value}")
            except Exception as query2_error:
                print(f"❌ MM/DD/YYYY query also failed: {query2_error}")
                # Let's check what the actual date format is
                print("\n--- Checking actual date format in database ---")
                format_check_query = """
                SELECT 
                    invoice_date->>'value' as date_value,
                    CASE 
                        WHEN invoice_date->>'value' ~ '^\d{4}-\d{2}-\d{2}' THEN 'YYYY-MM-DD'
                        WHEN invoice_date->>'value' ~ '^\d{1,2}/\d{1,2}/\d{4}' THEN 'MM/DD/YYYY'
                        WHEN invoice_date->>'value' ~ '^\d{1,2}-\d{1,2}-\d{4}' THEN 'MM-DD-YYYY'
                        ELSE 'OTHER'
                    END as format_type
                FROM icap_invoice 
                WHERE invoice_date IS NOT NULL 
                LIMIT 10
                """
                try:
                    format_result = await conn.fetch(format_check_query)
                    print("Date format analysis:")
                    formats = {}
                    for row in format_result:
                        fmt = row['format_type']
                        formats[fmt] = formats.get(fmt, 0) + 1
                        print(f"  {row['date_value']} -> {fmt}")
                    print(f"Format distribution: {formats}")
                except Exception as format_error:
                    print(f"Error checking formats: {format_error}")
        
        await conn.close()
        
    except Exception as e:
        print(f"❌ Connection failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_db_connection())