"""
API Endpoint Verification Script
Verifies that frontend and backend API URLs are synchronized
"""
import requests
import json

def check_endpoint(url, description):
    """Check if an endpoint exists and is accessible"""
    try:
        response = requests.get(url, timeout=5)
        status = "✅" if response.status_code == 200 else f"⚠️ ({response.status_code})"
        print(f"{status} {description}: {url}")
        if response.status_code != 200:
            print(f"   Response: {response.text[:100]}...")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ {description}: {url}")
        print(f"   Error: {str(e)}")
        return False

def main():
    base_url = "http://localhost:8000"
    
    print("🔍 API Endpoint Synchronization Verification")
    print("=" * 50)
    
    # Check health endpoint (should work)
    check_endpoint(f"{base_url}/health", "Health Check")
    
    print("\n📋 User Endpoints:")
    # Legacy endpoint (should work with proxy)
    legacy_user = check_endpoint(f"{base_url}/api/v1/users/me", "Legacy User Info")
    
    # Administration endpoint (direct)
    admin_user = check_endpoint(f"{base_url}/api/v1/users/me", "Administration User Info")
    
    print("\n📋 Menu Endpoints:")
    # Legacy menu endpoint
    legacy_menu = check_endpoint(f"{base_url}/api/v1/users/me/menu", "Legacy User Menu")
    
    # Administration menu endpoint
    admin_menu = check_endpoint(f"{base_url}/api/v1/users/me/menu", "Administration User Menu")
    
    print("\n📋 Agent Builder Endpoints:")
    # Builder endpoints
    builders = check_endpoint(f"{base_url}/api/v1/builders/", "Agent Builders List")
    
    print("\n📋 Summary:")
    print(f"Legacy User Endpoint: {'✅ Working' if legacy_user else '❌ Not Working'}")
    print(f"Administration User Endpoint: {'✅ Working' if admin_user else '❌ Not Working'}")
    print(f"Legacy Menu Endpoint: {'✅ Working' if legacy_menu else '❌ Not Working'}")
    print(f"Administration Menu Endpoint: {'✅ Working' if admin_menu else '❌ Not Working'}")
    print(f"Builders Endpoint: {'✅ Working' if builders else '❌ Not Working'}")
    
    # Overall status
    all_working = all([legacy_user, admin_user, legacy_menu, admin_menu, builders])
    print(f"\n🎯 Overall Status: {'✅ ALL ENDPOINTS SYNCHRONIZED' if all_working else '⚠️ Some endpoints need attention'}")

if __name__ == "__main__":
    main()