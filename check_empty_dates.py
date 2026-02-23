import asyncpg
import asyncio

async def check_empty_dates():
    conn = await asyncpg.connect(
        'postgresql://postgres:Icap#1234@icap-dev.cluster-cxrk1hzfixim.us-east-1.rds.amazonaws.com:5432/icap_dev'
    )
    
    # Check for empty date values
    result = await conn.fetch(
        "SELECT invoice_date->>'value' as date_value FROM icap_invoice WHERE invoice_date->>'value' = '' LIMIT 5"
    )
    print('Empty date values:')
    for row in result:
        print(f'  "{row["date_value"]}"')
    
    # Check for NULL date values
    result2 = await conn.fetch(
        "SELECT invoice_date->>'value' as date_value FROM icap_invoice WHERE invoice_date->>'value' IS NULL LIMIT 5"
    )
    print('NULL date values:')
    for row in result2:
        print(f'  {row["date_value"]}')
    
    await conn.close()

if __name__ == "__main__":
    asyncio.run(check_empty_dates())