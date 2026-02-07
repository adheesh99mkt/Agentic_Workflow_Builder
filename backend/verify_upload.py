import os
os.environ["SQLALCHEMY_WARN_20"] = "0"
import logging
logging.getLogger('sqlalchemy.engine').setLevel(logging.WARNING)
import asyncio
from sqlalchemy import select
from database import AsyncSessionLocal
from models import Tenant, TenantSchemaVersion
import uuid
import json

async def verify_upload():
    TENANT_ID = uuid.UUID("00000000-0000-0000-0000-000000000001")
    async with AsyncSessionLocal() as session:
        # Check Tenant
        res = await session.execute(select(Tenant).where(Tenant.id == TENANT_ID))
        tenant = res.scalar_one()
        print(f"VERIFY_START")
        print(f"VERSION:{tenant.schema_version}")
        
        metadata = tenant.schema_metadata
        if isinstance(metadata, str):
            metadata = json.loads(metadata)
        
        if metadata:
            print(f"TABLES:{[t.get('table_name') for t in metadata.get('tables', [])]}")
        else:
            print("METADATA_EMPTY")
        
        # Check Schema Versions
        res_v = await session.execute(
            select(TenantSchemaVersion).where(TenantSchemaVersion.tenant_id == TENANT_ID).order_by(TenantSchemaVersion.version.desc())
        )
        versions = res_v.scalars().all()
        print(f"HIST_COUNT:{len(versions)}")
        if versions:
            latest = versions[0]
            print(f"LATEST_V:{latest.version}, LATEST_ID:{latest.id}")
        print(f"VERIFY_END")

if __name__ == "__main__":
    asyncio.run(verify_upload())
