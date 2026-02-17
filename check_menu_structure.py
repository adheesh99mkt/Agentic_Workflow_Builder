#!/usr/bin/env python3
"""Check current menu structure and nesting capabilities"""

import asyncio
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from config import settings

async def check_menu_nesting():
    engine = create_async_engine(settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'))
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        print("=== CURRENT MENU STRUCTURE ANALYSIS ===")
        
        # Check for nested items
        result = await session.execute(text('SELECT COUNT(*) FROM menu_items WHERE parent_id IS NOT NULL'))
        nested_items = result.scalar()
        print(f"Currently nested menu items: {nested_items}")
        
        # Check total menu items
        result2 = await session.execute(text('SELECT COUNT(*) FROM menu_items'))
        total_items = result2.scalar()
        print(f"Total menu items: {total_items}")
        
        # Show current structure
        print("\n=== CURRENT MENU ITEMS ===")
        result3 = await session.execute(text('''
            SELECT 
                mi.name,
                mi.display_name,
                mi.parent_id,
                mc.name as category_name
            FROM menu_items mi
            JOIN menu_categories mc ON mi.category_id = mc.id
            ORDER BY mc.sort_order, mi.sort_order
            LIMIT 15
        '''))
        
        items = result3.fetchall()
        for item in items:
            parent_info = f" (child of {item[2][:8]}...)" if item[2] else " (root)"
            print(f"  {item[1]} [{item[0]}] - Category: {item[3]}{parent_info}")

if __name__ == "__main__":
    asyncio.run(check_menu_nesting())