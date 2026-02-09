
import asyncio
from sqlalchemy import select
from database import AsyncSessionLocal
from models import Tenant
from services.encryption import encrypt_credentials

async def update_tenant_db():
    async with AsyncSessionLocal() as session:
        # Get the first tenant
        stmt = select(Tenant).limit(1)
        result = await session.execute(stmt)
        tenant = result.scalar_one_or_none()
        
        if not tenant:
            print("No tenant found to update")
            return
            
        print(f"Updating tenant: {tenant.slug} ({tenant.id})")
        
        creds = {
            "host": "icap-dev.cluster-cxrk1hzfixim.us-east-1.rds.amazonaws.com",
            "port": 5432,
            "database": "icap_dev",
            "username": "postgres",
            "password": "Icap#1234",
            "ssl_enabled": True # Force SSL Enabled
        }
        
        tenant.db_config = {"encrypted": encrypt_credentials(creds)}
        await session.commit()
        print("Tenant database configuration updated successfully (SSL Enabled: True)")

if __name__ == "__main__":
    asyncio.run(update_tenant_db())
