import asyncio
from database import get_db
from models.db_class import MenuItem

async def check_signup_menu():
    async with get_db() as db:
        # Check if signup menu item exists and what URL it has
        result = await db.execute("SELECT name, url_pattern FROM menu_items WHERE name = 'signup'")
        items = result.fetchall()
        
        if items:
            for item in items:
                print(f"Menu item: {item[0]} -> {item[1]}")
        else:
            print("No signup menu item found")
        
        # Check all menu items with 'onboarding' in the name
        result = await db.execute("SELECT name, url_pattern FROM menu_items WHERE url_pattern LIKE '%onboarding%'")
        items = result.fetchall()
        
        if items:
            print("\nOnboarding menu items:")
            for item in items:
                print(f"  {item[0]} -> {item[1]}")
        else:
            print("\nNo onboarding menu items found")

if __name__ == "__main__":
    asyncio.run(check_signup_menu())