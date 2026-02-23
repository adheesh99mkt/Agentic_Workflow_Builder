"""
Debug 500 Error Investigation
Testing the exact scenario that causes 500 errors
"""

import requests
import traceback

def test_no_auth_scenario():
    """Test what happens when calling endpoints without authentication"""
    print("🔍 DEBUGGING 500 ERROR SCENARIO")
    print("=" * 50)
    
    base_url = "http://localhost:8000"
    
    # Test the exact endpoints that return 500
    endpoints = [
        "/api/v1/users/me",
        "/api/v1/users/me/menu", 
        "/api/v1/users/me",
        "/api/v1/users/me/menu"
    ]
    
    for endpoint in endpoints:
        print(f"\nTesting: {endpoint}")
        try:
            response = requests.get(f"{base_url}{endpoint}", timeout=10)
            print(f"Status: {response.status_code}")
            if response.status_code == 500:
                print(f"Error details: {response.json()}")
            elif response.status_code == 401:
                print("Expected: Authentication required")
            else:
                print(f"Response: {response.text[:200]}")
        except Exception as e:
            print(f"Exception: {e}")
            traceback.print_exc()

def analyze_error_patterns():
    """Analyze the error patterns to identify the root cause"""
    print("\n🔍 ERROR PATTERN ANALYSIS")
    print("=" * 30)
    
    print("Common 500 Error Scenarios:")
    print("1. No authentication token provided")
    print("2. Empty user_id in TokenData object") 
    print("3. Database lookup with invalid/empty user ID")
    print("4. Exception in get_current_user_info function")
    print()
    
    print("Root Cause Analysis:")
    print("- Legacy endpoints call get_current_user() which returns TokenData with empty user_id")
    print("- Code checks for user_id but still calls administration endpoints")
    print("- Administration endpoints fail when trying to lookup user with empty ID")
    print("- Exception is caught and converted to generic 500 error")

def show_fix_approach():
    """Show how to fix the 500 errors"""
    print("\n🔧 FIX APPROACH")
    print("=" * 20)
    
    print("The issue is in the legacy endpoint handlers in main.py:")
    print("1. When no auth token is provided, get_current_user() returns empty TokenData")
    print("2. The code checks for user_id but still proceeds to call administration endpoints")
    print("3. This causes database errors when looking up empty user IDs")
    print()
    
    print("Fix needed in main.py legacy endpoints:")
    print("- Properly handle the case when user_id is empty/None")
    print("- Return appropriate 401 Unauthorized instead of 500")
    print("- Don't call administration endpoints when user is not authenticated")

if __name__ == "__main__":
    test_no_auth_scenario()
    analyze_error_patterns() 
    show_fix_approach()