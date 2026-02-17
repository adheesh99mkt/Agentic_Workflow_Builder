#!/usr/bin/env python3
import os
import sys

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from sqlalchemy import create_engine, text
from config import settings

def check_menu_state():
    engine = create_engine(settings.database_url)
    
    with engine.connect() as conn:
        # Check categories
        print("=== MENU CATEGORIES ===")
        result = conn.execute(text("SELECT id, name, display_name, icon, sort_order FROM menu_categories ORDER BY sort_order"))
        categories = result.fetchall()
        for cat in categories:
            print(f"ID: {cat[0]}, Name: {cat[1]}, Display: {cat[2]}, Icon: {cat[3]}, Order: {cat[4]}")
        
        print("\n=== MENU ITEMS ===")
        result = conn.execute(text("""
            SELECT mi.id, mi.name, mi.display_name, mi.route, mi.icon, mi.sort_order, mc.name as category_name
            FROM menu_items mi 
            JOIN menu_categories mc ON mi.category_id = mc.id 
            ORDER BY mc.sort_order, mi.sort_order
        """))
        items = result.fetchall()
        for item in items:
            print(f"ID: {item[0]}, Name: {item[1]}, Display: {item[2]}, Route: {item[3]}, Icon: {item[4]}, Order: {item[5]}, Category: {item[6]}")
        
        print("\n=== ROLE MAPPINGS (SAMPLE) ===")
        result = conn.execute(text("""
            SELECT COUNT(*) as count FROM role_menu_item_mapping
        """))
        count = result.fetchone()[0]
        print(f"Total role mappings: {count}")
        
    engine.dispose()

if __name__ == "__main__":
    check_menu_state()