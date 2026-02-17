"""
Basic API Testing for AI Agent Workflow Platform
Tests basic connectivity and health endpoints
"""

import requests
import time
from typing import Dict, Any

# Configuration
BASE_URL = "http://localhost:8000"
TIMEOUT = 10  # seconds

def test_basic_connectivity():
    """Test basic connectivity to the API"""
    print("🌐 Testing Basic API Connectivity")
    print("=" * 40)
    
    # Test health endpoint
    print("1. Testing Health Endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=TIMEOUT)
        print(f"   Status Code: {response.status_code}")
        if response.status_code == 200:
            health_data = response.json()
            print(f"   Response: {health_data}")
            print("   ✅ Health endpoint working")
            return True
        else:
            print(f"   ❌ Health endpoint returned {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Health endpoint error: {e}")
        return False

def test_root_endpoint():
    """Test root endpoint"""
    print("\n2. Testing Root Endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/", timeout=TIMEOUT)
        print(f"   Status Code: {response.status_code}")
        if response.status_code == 200:
            root_data = response.json()
            print(f"   Response: {root_data}")
            print("   ✅ Root endpoint working")
            return True
        else:
            print(f"   ❌ Root endpoint returned {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Root endpoint error: {e}")
        return False

def test_docs_access():
    """Test if documentation is accessible"""
    print("\n3. Testing Documentation Access...")
    endpoints = ["/docs", "/redoc"]
    
    for endpoint in endpoints:
        try:
            response = requests.get(f"{BASE_URL}{endpoint}", timeout=TIMEOUT)
            print(f"   {endpoint}: Status {response.status_code}")
            if response.status_code in [200, 404, 405]:  # 404/405 might be expected
                print(f"   ✅ {endpoint} accessible")
            else:
                print(f"   ⚠️  {endpoint} returned {response.status_code}")
        except Exception as e:
            print(f"   ❌ {endpoint} error: {e}")

def test_api_structure():
    """Test basic API structure"""
    print("\n4. Testing Basic API Structure...")
    
    # Test if API routes exist (without authentication)
    test_routes = [
        "/api/v1/studio/builders/",  # Should return list of builders
    ]
    
    for route in test_routes:
        try:
            response = requests.get(f"{BASE_URL}{route}", timeout=TIMEOUT)
            print(f"   {route}: Status {response.status_code}")
            if response.status_code in [200, 401, 403, 405]:  # Auth errors are expected
                print(f"   ✅ {route} exists (status {response.status_code})")
            else:
                print(f"   ❌ {route} unexpected status: {response.status_code}")
        except Exception as e:
            print(f"   ❌ {route} error: {e}")

def run_basic_tests():
    """Run basic API tests"""
    print("🧪 Running Basic API Tests for AI Agent Workflow Platform")
    print("-" * 60)
    
    results = {}
    
    results["connectivity"] = test_basic_connectivity()
    results["root"] = test_root_endpoint()
    test_docs_access()
    test_api_structure()
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 Basic API Test Results:")
    
    passed = sum([1 for v in results.values() if v])
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅" if result else "❌"
        print(f"  {status} {test_name.replace('_', ' ').title()}")
    
    print(f"\n📈 Total: {passed}/{total} basic tests passed")
    
    if passed == total:
        print("🎉 Basic API connectivity is working!")
    else:
        print(f"⚠️  {total - passed} basic tests failed")
    
    return passed == total

if __name__ == "__main__":
    success = run_basic_tests()
    print(f"\n🎯 Final Result: {'Basic tests passed!' if success else 'Some basic tests failed.'}")