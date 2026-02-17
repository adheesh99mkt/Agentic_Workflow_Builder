#!/usr/bin/env python3
"""Demonstrate correct workspace role-based menu architecture"""

import asyncio
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from config import settings

async def show_correct_menu_architecture():
    engine = create_async_engine(settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'))
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        print("=== CORRECT WORKSPACE ROLE-BASED MENU ARCHITECTURE ===")
        
        # Show that menu permissions are based on workspace roles
        result = await session.execute(text('SELECT COUNT(*) FROM role_menu_item_mapping'))
        total_mappings = result.scalar()
        print(f"Total role-menu mappings: {total_mappings}")
        
        result2 = await session.execute(text('SELECT DISTINCT workspace_role_id FROM role_menu_item_mapping'))
        unique_workspace_roles = len(result2.fetchall())
        print(f"Unique workspace roles with menu mappings: {unique_workspace_roles}")
        
        # Show the relationship structure
        print("\n=== ARCHITECTURE FLOW ===")
        print("1. Users → have → Workspace Roles (UUIDs)")
        print("2. Workspace Roles → mapped to → Menu Items")
        print("3. Master Roles → provide → Hierarchy/Inheritance")
        print("4. BUT Menu Permissions → based on → Workspace Role mappings")
        
        # Show sample data
        result3 = await session.execute(text('''
            SELECT 
                wr.id as workspace_role_id,
                mr.name as master_role_name,
                COUNT(rmm.menu_item_id) as menu_items_count
            FROM workspace_roles wr
            JOIN master_roles mr ON wr.master_role_id = mr.id
            LEFT JOIN role_menu_item_mapping rmm ON wr.id = rmm.workspace_role_id
            WHERE wr.is_system_role = true
            GROUP BY wr.id, mr.name
            ORDER BY mr.name, wr.id
            LIMIT 8
        '''))
        
        print("\n=== SAMPLE WORKSPACE ROLE MENU MAPPINGS ===")
        for row in result3.fetchall():
            workspace_role_id = str(row[0])
            print(f"Workspace Role: {workspace_role_id[:8]}...")
            print(f"  Master Role: {row[1]}")
            print(f"  Menu Items: {row[2]}")
            print()

if __name__ == "__main__":
    asyncio.run(show_correct_menu_architecture())