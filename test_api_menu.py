import requests
import json

def test_menu_api():
    try:
        # Test the menu endpoint
        response = requests.get('http://localhost:8000/api/v1/users/me/menu', timeout=10)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            menu_data = response.json()
            print("Menu Data:")
            print(json.dumps(menu_data, indent=2))
            
            # Check if developer category exists
            menu_items = menu_data.get('menu', [])
            developer_category = None
            
            for category in menu_items:
                if category.get('name') == 'developer':
                    developer_category = category
                    break
            
            if developer_category:
                print(f"\n✅ Developer category found!")
                print(f"Display Name: {developer_category.get('display_name')}")
                print(f"Children count: {len(developer_category.get('children', []))}")
                
                children = developer_category.get('children', [])
                for child in children:
                    print(f"  - {child.get('display_name')} ({child.get('name')}) -> {child.get('route')}")
            else:
                print(f"\n❌ Developer category NOT found in menu")
                print("Available categories:")
                for category in menu_items:
                    print(f"  - {category.get('display_name')} ({category.get('name')})")
        else:
            print(f"Error: {response.status_code}")
            print(response.text)
            
    except Exception as e:
        print(f"Failed to connect to API: {e}")

if __name__ == "__main__":
    test_menu_api()