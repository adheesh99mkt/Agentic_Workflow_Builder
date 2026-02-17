#!/usr/bin/env python3
"""Example of how to create custom roles that inherit workspace_user permissions"""

import asyncio
from sqlalchemy import text, select
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from config import settings
import uuid

async def create_custom_role_example():
    engine = create_async_engine(settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'))
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        print("=== CUSTOM ROLE CREATION EXAMPLE ===")
        
        # 1. First, get the workspace_user master role
        result = await session.execute(text('''
            SELECT id FROM master_roles WHERE name = 'workspace_user'
        '''))
        workspace_user_master_role = result.fetchone()
        
        if not workspace_user_master_role:
            print("❌ workspace_user master role not found!")
            return
            
        master_role_id = workspace_user_master_role[0]
        print(f"Found workspace_user master role: {master_role_id}")
        
        # 2. Create a custom role that inherits workspace_user permissions
        # This would typically be done through your API, but here's the database approach:
        
        # Example: Creating a custom role "data_analyst" 
        # that inherits workspace_user menu permissions
        
        custom_role_name = "data_analyst"
        custom_role_description = "Data Analyst role with workspace_user permissions"
        workspace_id = "some-workspace-id"  # This would be a real workspace ID
        
        print(f"\nCreating custom role: {custom_role_name}")
        print(f"Inherits permissions from: workspace_user (master role ID: {master_role_id})")
        
        # 3. The key insight: 
        # Custom roles should use workspace_user master_role_id for menu permissions
        # but have their own custom name/description
        
        # Check existing approach in the codebase:
        result = await session.execute(text('''
            SELECT COUNT(*) FROM workspace_roles 
            WHERE master_role_id = :master_id AND is_system_role = false
        '''), {'master_id': master_role_id})
        
        custom_role_count = result.scalar()
        print(f"Existing custom roles inheriting workspace_user permissions: {custom_role_count}")
        
        # 4. Menu inheritance explanation:
        print("\n=== MENU PERMISSION INHERITANCE ===")
        print("Custom roles inherit menu permissions through:")
        print("1. Using workspace_user master_role_id in workspace_roles table")
        print("2. Getting same role_menu_item_mapping entries as workspace_user")
        print("3. Displaying custom role name to users while using workspace_user permissions internally")
        
        # 5. Show what menu items workspace_user has (these will be inherited)
        result = await session.execute(text('''
            SELECT mi.name, mi.display_name
            FROM role_menu_item_mapping rmm
            JOIN workspace_roles wr ON rmm.workspace_role_id = wr.id
            JOIN master_roles mr ON wr.master_role_id = mr.id
            JOIN menu_items mi ON rmm.menu_item_id = mi.id
            WHERE mr.name = 'workspace_user' AND rmm.is_visible = true
            LIMIT 5
        '''))
        
        menu_items = result.fetchall()
        print(f"\nworkspace_user menu items (inherited by custom roles):")
        for item in menu_items:
            print(f"  - {item[0]} ({item[1]})")

if __name__ == "__main__":
    asyncio.run(create_custom_role_example())