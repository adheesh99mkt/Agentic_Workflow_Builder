import asyncio
import asyncpg

async def list_tables():
    try:
        conn = await asyncpg.connect(
            host='icap-dev.cluster-cxrk1hzfixim.us-east-1.rds.amazonaws.com',
            port=5432,
            database='postgres',
            user='postgres',
            password='Icap#1234'
        )
        tables = await conn.fetch("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public'")
        for table in tables:
            print(table['table_name'])
        await conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(list_tables())