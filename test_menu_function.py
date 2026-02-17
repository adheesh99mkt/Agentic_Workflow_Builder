#!/usr/bin/env python3
"""Direct test of menu retrieval function"""

import asyncio
import uuid
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from config import settings
from middleware.auth import get_user_menu_items
from models import User

async def test_menu_retrieval():
    engine = create_async_engine(settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'))
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        # Get a sample user
        result = await session.execute(text('SELECT keycloak_id FROM users LIMIT 1'))
        user_row = result.fetchone()
        
        if user_row:
            user_id = str(user_row[0])
            print(f'Testing menu retrieval for user: {user_id}')
            
            # Test the menu retrieval function
            try:
                menu_items = await get_user_menu_items(session, user_id)
                print(f'Retrieved {len(menu_items)} menu items:')
                for item in menu_items:
                    print(f'  - {item["name"]} ({item["display_name"]}) - Category: {item.get("category", "N/A")}')
            except Exception as e:
                print(f'Error retrieving menu items: {e}')
                import traceback
                traceback.print_exc()
        else:
            print('No users found in database')

if __name__ == "__main__":
    asyncio.run(test_menu_retrieval())