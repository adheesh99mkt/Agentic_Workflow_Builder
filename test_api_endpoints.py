"""
API Endpoint Testing for AI Agent Workflow Platform

Tests all available API endpoints to verify the application is functioning correctly.
"""

import requests
import json
import time
from typing import Dict, Any, List
import uuid

# Configuration
BASE_URL = "http://localhost:8000"
TIMEOUT = 30  # seconds

class APITester:
    def __init__(self, base_url: str = BASE_URL):
        self.base_url = base_url
        self.session = requests.Session()
        self.test_results = {}
        
    def make_request(self, method: str, endpoint: str, **kwargs) -> Dict[str, Any]:
        """Make an API request and return response info"""
        url = f"{self.base_url}{endpoint}"
        print(f"  {method.upper()} {url}")
        
        try:
            response = self.session.request(method, url, timeout=TIMEOUT, **kwargs)
            return {
                "status_code": response.status_code,
                "success": 200 <= response.status_code < 300,
                "response": response.json() if response.content else {},
                "headers": dict(response.headers),
                "error": None
            }
        except Exception as e:
            print(f"    ❌ Request failed: {e}")
            return {
                "status_code": None,
                "success": False,
                "response": {},
                "headers": {},
                "error": str(e)
            }
    
    def test_health_endpoint(self) -> bool:
        """Test health check endpoint"""
        print("\n🔍 Testing Health Endpoint...")
        result = self.make_request("GET", "/health")
        
        if result["success"]:
            print(f"  ✅ Health check passed: {result['response']}")
            return True
        else:
            print(f"  ❌ Health check failed: {result['status_code']}")
            return False
    
    def test_root_endpoint(self) -> bool:
        """Test root endpoint"""
        print("\n🏠 Testing Root Endpoint...")
        result = self.make_request("GET", "/")
        
        if result["success"]:
            print(f"  ✅ Root endpoint accessible: {result['response'].get('message', 'OK')}")
            return True
        else:
            print(f"  ❌ Root endpoint failed: {result['status_code']}")
            return False
    
    def test_docs_endpoints(self) -> bool:
        """Test documentation endpoints"""
        print("\n📚 Testing Documentation Endpoints...")
        endpoints = ["/docs", "/redoc"]
        all_good = True
        
        for endpoint in endpoints:
            result = self.make_request("GET", endpoint)
            if result["status_code"] in [200, 404]:  # 404 might be acceptable if docs are disabled
                print(f"  ✅ {endpoint}: {result['status_code']}")
            else:
                print(f"  ❌ {endpoint}: {result['status_code']}")
                all_good = False
                
        return all_good
    
    def test_workspace_endpoints(self) -> bool:
        """Test workspace-related endpoints"""
        print("\n🏢 Testing Workspace Endpoints...")
        endpoints = [
            ("/api/v1/workspaces/", "GET"),
            ("/api/v1/workspaces/", "POST")  # Will likely fail without auth/data but should return appropriate error
        ]
        
        all_tested = True
        for endpoint, method in endpoints:
            result = self.make_request(method, endpoint)
            # Expect either success or proper auth/validation errors
            expected = result["status_code"] in [200, 401, 403, 422]
            print(f"  {method} {endpoint}: {result['status_code']} ({'✅' if expected else '❌'})")
            if not expected:
                all_tested = False
                
        return all_tested
    
    def test_studio_endpoints(self) -> bool:
        """Test studio-related endpoints"""
        print("\n🎨 Testing Studio Endpoints...")
        endpoints = [
            ("/api/v1/studio/agents/", "GET"),
            ("/api/v1/studio/executions/", "GET"),
            ("/api/v1/studio/templates/", "GET"),
            ("/api/v1/studio/builders/", "GET")
        ]
        
        all_tested = True
        for endpoint, method in endpoints:
            result = self.make_request(method, endpoint)
            # Expect either success or proper auth errors
            expected = result["status_code"] in [200, 401, 403, 405]  # 405 is OK for unsupported methods
            print(f"  {method} {endpoint}: {result['status_code']} ({'✅' if expected else '❌'})")
            if not expected:
                all_tested = False
                
        return all_tested
    
    def test_developer_endpoints(self) -> bool:
        """Test developer-related endpoints"""
        print("\n💻 Testing Developer Endpoints...")
        endpoints = [
            ("/api/v1/developer/schema/", "GET"),
            ("/api/v1/developer/validation/", "GET"),
            ("/api/v1/developer/schema_intelligence/", "GET")
        ]
        
        all_tested = True
        for endpoint, method in endpoints:
            result = self.make_request(method, endpoint)
            # Expect either success or proper auth errors
            expected = result["status_code"] in [200, 401, 403, 404, 405]
            print(f"  {method} {endpoint}: {result['status_code']} ({'✅' if expected else '❌'})")
            if not expected:
                all_tested = False
                
        return all_tested
    
    def test_profile_endpoints(self) -> bool:
        """Test profile-related endpoints"""
        print("\n👤 Testing Profile Endpoints...")
        endpoints = [
            ("/api/v1/profile/auth/", "GET"),
            ("/api/v1/profile/settings/", "GET")
        ]
        
        all_tested = True
        for endpoint, method in endpoints:
            result = self.make_request(method, endpoint)
            # Expect auth errors or success
            expected = result["status_code"] in [200, 401, 403, 404, 405]
            print(f"  {method} {endpoint}: {result['status_code']} ({'✅' if expected else '❌'})")
            if not expected:
                all_tested = False
                
        return all_tested
    
    def test_settings_endpoints(self) -> bool:
        """Test settings-related endpoints"""
        print("\n⚙️  Testing Settings Endpoints...")
        endpoints = [
            ("/api/v1/settings/", "GET"),
        ]
        
        all_tested = True
        for endpoint, method in endpoints:
            result = self.make_request(method, endpoint)
            expected = result["status_code"] in [200, 401, 403, 404, 405]
            print(f"  {method} {endpoint}: {result['status_code']} ({'✅' if expected else '❌'})")
            if not expected:
                all_tested = False
                
        return all_tested
    
    def test_admin_endpoints(self) -> bool:
        """Test administration endpoints"""
        print("\n🛡️  Testing Administration Endpoints...")
        endpoints = [
            ("/api/v1/administration/platform_admin/", "GET"),
            ("/api/v1/administration/consumers/", "GET"),
            ("/api/v1/administration/workspaces/", "GET"),
            ("/api/v1/administration/users/", "GET"),
            ("/api/v1/administration/roles/", "GET"),
            ("/api/v1/administration/invitations/", "GET")
        ]
        
        all_tested = True
        for endpoint, method in endpoints:
            result = self.make_request(method, endpoint)
            expected = result["status_code"] in [200, 401, 403, 404, 405]
            print(f"  {method} {endpoint}: {result['status_code']} ({'✅' if expected else '❌'})")
            if not expected:
                all_tested = False
                
        return all_tested
    
    def run_comprehensive_test(self) -> Dict[str, Any]:
        """Run comprehensive API testing"""
        print("🧪 Running Comprehensive API Endpoint Testing")
        print("=" * 60)
        
        tests = [
            ("Health Check", self.test_health_endpoint),
            ("Root Endpoint", self.test_root_endpoint),
            ("Documentation", self.test_docs_endpoints),
            ("Workspaces", self.test_workspace_endpoints),
            ("Studio", self.test_studio_endpoints),
            ("Developer", self.test_developer_endpoints),
            ("Profile", self.test_profile_endpoints),
            ("Settings", self.test_settings_endpoints),
            ("Administration", self.test_admin_endpoints),
        ]
        
        results = {}
        for test_name, test_func in tests:
            try:
                print(f"\n📋 Running {test_name} Tests...")
                result = test_func()
                results[test_name] = result
                status = "✅ PASS" if result else "❌ FAIL"
                print(f"  Result: {status}")
            except Exception as e:
                print(f"  ❌ Error in {test_name}: {e}")
                results[test_name] = False
        
        # Summary
        print("\n" + "=" * 60)
        print("📊 API Testing Summary:")
        passed = sum(results.values())
        total = len(results)
        
        for test_name, result in results.items():
            status = "✅" if result else "❌"
            print(f"  {status} {test_name}")
        
        print(f"\n📈 Total: {passed}/{total} test groups passed")
        
        if passed == total:
            print("🎉 All API endpoint tests passed!")
        else:
            print(f"⚠️  {total - passed} test groups had issues")
        
        return {
            "results": results,
            "passed": passed,
            "total": total,
            "all_passed": passed == total
        }

def main():
    """Main function to run API tests"""
    print("🚀 Starting API Endpoint Testing for AI Agent Workflow Platform")
    print(f"Testing base URL: {BASE_URL}")
    print("-" * 60)
    
    tester = APITester(BASE_URL)
    results = tester.run_comprehensive_test()
    
    print(f"\n🎯 Final Result: {'All tests passed!' if results['all_passed'] else 'Some tests failed.'}")
    
    return results['all_passed']

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)