#!/usr/bin/env python3
"""
Script to create a test workspace for the public endpoint to work with
"""

import asyncio
import os
import sys
from pathlib import Path

# Add the backend directory to the Python path
backend_dir = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_dir))

from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy import text
from backend.models import Workspace, WorkspaceStatus, DBType
from backend.config import settings
import uuid
import json

async def create_test_workspace():
    # Create async engine
    engine = create_async_engine(
        settings.database_url.replace("postgresql://", "postgresql+asyncpg://")
    )
    
    async with engine.begin() as conn:
        # Insert a test workspace
        workspace_id = str(uuid.uuid4())
        test_workspace = {
            'id': workspace_id,
            'name': 'Demo Workspace',
            'slug': 'demo-workspace',
            'status': 'active',
            'db_type': 'postgresql',
            'schema_version': 1,
            'db_config': '{"encrypted": "dummy_encrypted_config"}',
            'schema_metadata': '{}',
            'created_at': text("(now())"),
            'updated_at': text("(now())"),
            'parent_workspace_id': None
        }
        
        # Insert the workspace
        await conn.execute(text("""
            INSERT INTO workspaces (id, name, slug, status, db_type, schema_version, db_config, schema_metadata, created_at, updated_at, parent_workspace_id)
            VALUES (:id, :name, :slug, :status, :db_type, :schema_version, :db_config, :schema_metadata, (now()), (now()), :parent_workspace_id)
        """), test_workspace)
        
        await conn.commit()
        print(f"✅ Test workspace created successfully!")
        print(f"   ID: {workspace_id}")
        print(f"   Name: Demo Workspace")
        print(f"   Slug: demo-workspace")
        print(f"   Status: active")
        
    await engine.dispose()

if __name__ == "__main__":
    print("Creating test workspace...")
    asyncio.run(create_test_workspace())