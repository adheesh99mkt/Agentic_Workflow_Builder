#!/usr/bin/env python3
"""Test the menu structure and identify rendering issues"""

import asyncio
import requests
import json
from config import settings

def test_menu_structure():
    print("=== TESTING MENU STRUCTURE ===")
    
    # Test the /me/menu endpoint
    try:
        response = requests.get('http://localhost:8000/api/v1/users/me/menu', timeout=10)
        if response.status_code == 200:
            menu_data = response.json()
            print("Menu endpoint response:")
            print(json.dumps(menu_data, indent=2))
            
            # Analyze structure
            menu_items = menu_data.get('menu', [])
            print(f"\nTotal top-level menu items: {len(menu_items)}")
            
            for i, item in enumerate(menu_items):
                print(f"\nItem {i+1}:")
                print(f"  Name: {item.get('name')}")
                print(f"  Display Name: {item.get('display_name')}")
                print(f"  Route: {item.get('route')}")
                print(f"  Children: {len(item.get('children', []))}")
                if item.get('children'):
                    for j, child in enumerate(item.get('children', [])[:3]):  # Show first 3 children
                        print(f"    Child {j+1}: {child.get('display_name')} -> {child.get('route')}")
        else:
            print(f"Error: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"Failed to connect to API: {e}")
        
    # Also test the flat structure from /me endpoint
    try:
        response = requests.get('http://localhost:8000/api/v1/users/me', timeout=10)
        if response.status_code == 200:
            user_data = response.json()
            menu_items = user_data.get('menu_items', [])
            print(f"\n=== FLAT MENU STRUCTURE ===")
            print(f"Total menu items: {len(menu_items)}")
            for item in menu_items[:10]:  # Show first 10 items
                print(f"  {item.get('display_name')} [{item.get('category')}] -> {item.get('route')}")
        else:
            print(f"Error getting /me: {response.status_code}")
    except Exception as e:
        print(f"Failed to get /me endpoint: {e}")

if __name__ == "__main__":
    test_menu_structure()