"""
Deep Debug 500 Error
Investigate the exact cause of the 500 errors
"""

import requests
import traceback
import sys

def deep_debug_500():
    """Deep dive into what's causing the 500 errors"""
    print("🔍 DEEP 500 ERROR DEBUGGING")
    print("=" * 50)
    
    base_url = "http://localhost:8000"
    
    # Test the problematic endpoint
    endpoint = "/api/v1/users/me"
    print(f"Testing endpoint: {endpoint}")
    
    try:
        response = requests.get(f"{base_url}{endpoint}", timeout=15)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 500:
            print(f"500 Error Response: {response.json()}")
            print("\nThis suggests the server-side exception handler is catching an error")
            print("and converting it to a generic 500 response.")
            
        elif response.status_code == 401:
            print("✅ Good! Server now returns 401 instead of 500")
            print(f"Response: {response.json()}")
            
        else:
            print(f"Unexpected status: {response.status_code}")
            print(f"Response: {response.text[:200]}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Server not accessible - make sure backend is running")
        print("Try: cd backend && python main.py")
        return
    except Exception as e:
        print(f"❌ Request failed: {e}")
        traceback.print_exc()
        return
    
    # Let's also check if we can get more detailed error info
    print("\n📋 SERVER HEALTH CHECK:")
    try:
        health_response = requests.get(f"{base_url}/health", timeout=5)
        print(f"Health endpoint: {health_response.status_code}")
        if health_response.status_code == 200:
            print(f"Server info: {health_response.json()}")
        else:
            print(f"Health check failed: {health_response.text}")
    except Exception as e:
        print(f"Health check failed: {e}")

def analyze_possible_causes():
    """Analyze what might be causing the 500 errors"""
    print("\n🔍 ANALYZING POSSIBLE CAUSES:")
    print("=" * 30)
    
    print("Common causes of 500 errors in our case:")
    print("1. Database connection issues")
    print("2. Authentication middleware exceptions")
    print("3. Keycloak integration problems") 
    print("4. Missing environment variables")
    print("5. Circular import issues in the fixed code")
    print()
    
    print("To debug further:")
    print("- Check backend server logs for detailed error traces")
    print("- Verify Keycloak is running and accessible")
    print("- Ensure database connection is working")
    print("- Check if all required environment variables are set")

def show_manual_debug_steps():
    """Show manual steps to debug the issue"""
    print("\n🔧 MANUAL DEBUGGING STEPS:")
    print("=" * 30)
    
    print("1. Start backend server in debug mode:")
    print("   cd backend")
    print("   python main.py")
    print()
    
    print("2. Watch the server logs for error traces when you make requests")
    print()
    
    print("3. Test with curl to see full error details:")
    print("   curl -v http://localhost:8000/api/v1/users/me")
    print()
    
    print("4. Check if the fix was actually applied:")
    print("   Look for the updated code in backend/main.py")
    print("   around lines 206-225 and 227-246")

if __name__ == "__main__":
    deep_debug_500()
    analyze_possible_causes()
    show_manual_debug_steps()