#!/usr/bin/env python3
"""Show correct approach for custom roles using workspace role inheritance"""

import asyncio
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from config import settings

async def demonstrate_custom_role_approach():
    engine = create_async_engine(settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'))
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        print("=== CORRECT CUSTOM ROLE APPROACH ===")
        print("(Based on workspace roles, not master roles)")
        
        # 1. Show current workspace_user mappings as template
        print("\n1. Reference workspace_user workspace role mappings:")
        result = await session.execute(text('''
            SELECT wr.id as workspace_role_id, COUNT(rmm.menu_item_id) as menu_count
            FROM workspace_roles wr
            JOIN master_roles mr ON wr.master_role_id = mr.id
            LEFT JOIN role_menu_item_mapping rmm ON wr.id = rmm.workspace_role_id
            WHERE mr.name = 'workspace_user' AND wr.is_system_role = true
            GROUP BY wr.id
            LIMIT 1
        '''))
        
        template_role = result.fetchone()
        if template_role:
            template_role_id = str(template_role[0])
            template_menu_count = template_role[1]
            print(f"   Template workspace role: {template_role_id[:8]}... ({template_menu_count} menu items)")
        
        # 2. Correct approach for custom roles
        print("\n2. CORRECT APPROACH FOR CUSTOM ROLES:")
        print("   Option A: Clone workspace role with same menu mappings")
        print("   Option B: Create new workspace role with custom workspace_user menu mappings")
        
        # 3. Show how to clone menu mappings
        print("\n3. Cloning process:")
        print("   • Create new workspace role with custom name")
        print("   • Copy all role_menu_item_mapping entries from workspace_user workspace role")
        print("   • Use new workspace role ID in mappings (not master role ID)")
        
        # 4. Demonstrate the query structure
        print("\n4. Menu retrieval query (workspace role-based):")
        print("   SELECT menu_items.* ")
        print("   FROM menu_items")
        print("   JOIN role_menu_item_mapping ON menu_items.id = role_menu_item_mapping.menu_item_id")
        print("   WHERE role_menu_item_mapping.workspace_role_id = :user_workspace_role_id")
        print("   AND role_menu_item_mapping.is_visible = true")
        
        # 5. Show what this means for custom roles
        print("\n5. For a custom 'data_analyst' role:")
        print("   • Create workspace role: name='data_analyst', master_role_id=workspace_user_master_id")
        print("   • Copy menu mappings from workspace_user workspace role to new workspace role")
        print("   • Menu system queries new workspace role ID, not master role")
        print("   • Users see 'Data Analyst' but get workspace_user menu permissions")

if __name__ == "__main__":
    asyncio.run(demonstrate_custom_role_approach())