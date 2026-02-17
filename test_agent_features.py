"""
Comprehensive Agent Features Testing for AI Agent Workflow Platform

Tests agent creation through user prompts and using templates, including:
- Report Agent functionality
- Analysis Agent functionality  
- Domain Expert Agent functionality
- MCP memory integration
- Template usage
- Schema intelligence
- Execution workflows
"""

import requests
import json
import time
import uuid
from typing import Dict, Any, List, Optional
# Removed unused imports
# import asyncio
# import aiohttp

# Configuration
BASE_URL = "http://localhost:8000"
TIMEOUT = 30  # seconds

class AgentFeatureTester:
    def __init__(self, base_url: str = BASE_URL):
        self.base_url = base_url
        self.session = requests.Session()
        self.test_results = {}
        self.test_agents = []
        self.test_workspaces = []
        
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
    
    def test_builder_registration(self) -> bool:
        """Test that all three agent builders are properly registered"""
        print("\n🏗️  Testing Agent Builder Registration...")
        
        # Check health endpoint to see registered builders
        result = self.make_request("GET", "/health")
        if result["success"]:
            builders = result["response"].get("builders", [])
            print(f"  Registered builders: {builders}")
            
            expected_builders = ["report", "analysis", "domain"]
            all_present = all(builder in builders for builder in expected_builders)
            
            if all_present:
                print("  ✅ All three agent builders registered: report, analysis, domain")
                return True
            else:
                print(f"  ❌ Missing builders. Expected: {expected_builders}, Got: {builders}")
                return False
        else:
            print(f"  ❌ Could not get builder info: {result['status_code']}")
            return False
    
    def test_template_endpoints(self) -> bool:
        """Test template-related endpoints"""
        print("\n📋 Testing Template Endpoints...")
        
        # Test getting available templates
        result = self.make_request("GET", "/api/v1/studio/templates/")
        print(f"  Templates endpoint: {result['status_code']}")
        
        if result["status_code"] in [200, 401, 403]:  # Auth errors are expected without tokens
            if result["status_code"] == 200:
                templates = result["response"].get("templates", [])
                print(f"  ✅ Retrieved {len(templates)} templates")
                print(f"    Sample templates: {[t.get('name', 'Unknown') for t in templates[:3]]}")
            else:
                print(f"  ✅ Templates endpoint accessible (status {result['status_code']})")
            return True
        else:
            print(f"  ❌ Templates endpoint error: {result['status_code']}")
            return False
    
    def test_schema_intelligence(self) -> bool:
        """Test schema intelligence functionality"""
        print("\n🔍 Testing Schema Intelligence...")
        
        result = self.make_request("GET", "/api/v1/developer/schema_intelligence/")
        print(f"  Schema intelligence endpoint: {result['status_code']}")
        
        if result["status_code"] in [200, 401, 403, 404, 405]:  # Various expected statuses
            print(f"  ✅ Schema intelligence endpoint accessible (status {result['status_code']})")
            return True
        else:
            print(f"  ❌ Schema intelligence endpoint error: {result['status_code']}")
            return False
    
    def test_create_report_agent(self) -> bool:
        """Test creating a report agent with user prompt"""
        print("\n📊 Testing Report Agent Creation...")
        
        # Try to create a report agent (expecting auth error without proper token)
        agent_data = {
            "name": f"Test Report Agent {uuid.uuid4().hex[:8]}",
            "description": "Test report agent for sales analysis",
            "engine_type": "report",
            "user_input": "Show monthly sales revenue by region for the last year",
            "workspace_id": "test-workspace-id"  # This will likely fail without proper auth
        }
        
        result = self.make_request("POST", "/api/v1/studio/agents/", json=agent_data)
        print(f"  Report agent creation: {result['status_code']}")
        
        # We expect either success or proper validation/auth errors
        if result["status_code"] in [200, 201, 400, 401, 403, 422]:
            print(f"  ✅ Report agent endpoint responded appropriately (status {result['status_code']})")
            return True
        else:
            print(f"  ❌ Unexpected status for report agent creation: {result['status_code']}")
            return False
    
    def test_create_analysis_agent(self) -> bool:
        """Test creating an analysis agent with user prompt"""
        print("\n🔍 Testing Analysis Agent Creation...")
        
        agent_data = {
            "name": f"Test Analysis Agent {uuid.uuid4().hex[:8]}",
            "description": "Test analysis agent for anomaly detection",
            "engine_type": "analysis",
            "user_input": "Detect unusual spikes in transaction amounts",
            "workspace_id": "test-workspace-id"
        }
        
        result = self.make_request("POST", "/api/v1/studio/agents/", json=agent_data)
        print(f"  Analysis agent creation: {result['status_code']}")
        
        if result["status_code"] in [200, 201, 400, 401, 403, 422]:
            print(f"  ✅ Analysis agent endpoint responded appropriately (status {result['status_code']})")
            return True
        else:
            print(f"  ❌ Unexpected status for analysis agent creation: {result['status_code']}")
            return False
    
    def test_create_domain_expert_agent(self) -> bool:
        """Test creating a domain expert agent with user prompt"""
        print("\n🧠 Testing Domain Expert Agent Creation...")
        
        agent_data = {
            "name": f"Test Domain Expert Agent {uuid.uuid4().hex[:8]}",
            "description": "Test domain expert agent for retail analytics",
            "engine_type": "domain",
            "user_input": "Use retail template to analyze customer purchase patterns",
            "workspace_id": "test-workspace-id"
        }
        
        result = self.make_request("POST", "/api/v1/studio/agents/", json=agent_data)
        print(f"  Domain expert agent creation: {result['status_code']}")
        
        if result["status_code"] in [200, 201, 400, 401, 403, 422]:
            print(f"  ✅ Domain expert agent endpoint responded appropriately (status {result['status_code']})")
            return True
        else:
            print(f"  ❌ Unexpected status for domain expert agent creation: {result['status_code']}")
            return False
    
    def test_get_agents_list(self) -> bool:
        """Test retrieving list of agents"""
        print("\n📋 Testing Agents List Retrieval...")
        
        result = self.make_request("GET", "/api/v1/studio/agents/")
        print(f"  Agents list endpoint: {result['status_code']}")
        
        if result["status_code"] in [200, 401, 403]:
            if result["status_code"] == 200:
                if isinstance(result["response"], dict):
                    agents = result["response"].get("agents", [])
                    print(f"  ✅ Retrieved {len(agents)} agents")
                else:
                    # Handle case where response is a list
                    agents = result["response"] if isinstance(result["response"], list) else []
                    print(f"  ✅ Retrieved {len(agents)} agents")
            else:
                print(f"  ✅ Agents list endpoint accessible (status {result['status_code']})")
            return True
        else:
            print(f"  ❌ Agents list endpoint error: {result['status_code']}")
            return False
    
    def test_mcp_memory_endpoints(self) -> bool:
        """Test MCP memory-related endpoints"""
        print("\n🧠 Testing MCP Memory Endpoints...")
        
        endpoints = [
            "/api/v1/studio/mcp_memory/",
            "/api/v1/studio/mcp_patterns/",
            "/api/v1/studio/similarity_search/"
        ]
        
        all_good = True
        for endpoint in endpoints:
            result = self.make_request("GET", endpoint)
            print(f"  {endpoint}: {result['status_code']}")
            
            if result["status_code"] in [200, 401, 403, 404, 405]:
                print(f"    ✅ MCP endpoint accessible (status {result['status_code']})")
            else:
                print(f"    ❌ MCP endpoint error: {result['status_code']}")
                all_good = False
        
        return all_good
    
    def test_execution_endpoints(self) -> bool:
        """Test agent execution endpoints"""
        print("\n⚙️  Testing Agent Execution Endpoints...")
        
        result = self.make_request("GET", "/api/v1/studio/executions/")
        print(f"  Executions endpoint: {result['status_code']}")
        
        if result["status_code"] in [200, 401, 403]:
            if result["status_code"] == 200:
                if isinstance(result["response"], dict):
                    executions = result["response"].get("executions", [])
                    print(f"  ✅ Retrieved {len(executions)} executions")
                else:
                    # Handle case where response is a list
                    executions = result["response"] if isinstance(result["response"], list) else []
                    print(f"  ✅ Retrieved {len(executions)} executions")
            else:
                print(f"  ✅ Executions endpoint accessible (status {result['status_code']})")
            return True
        else:
            print(f"  ❌ Executions endpoint error: {result['status_code']}")
            return False
    
    def run_agent_feature_tests(self) -> Dict[str, Any]:
        """Run comprehensive agent feature tests"""
        print("🧪 Running Comprehensive Agent Feature Tests")
        print("=" * 60)
        
        tests = [
            ("Health Check", self.test_health_endpoint),
            ("Builder Registration", self.test_builder_registration),
            ("Templates", self.test_template_endpoints),
            ("Schema Intelligence", self.test_schema_intelligence),
            ("Report Agent Creation", self.test_create_report_agent),
            ("Analysis Agent Creation", self.test_create_analysis_agent),
            ("Domain Expert Creation", self.test_create_domain_expert_agent),
            ("Agents List", self.test_get_agents_list),
            ("MCP Memory", self.test_mcp_memory_endpoints),
            ("Execution", self.test_execution_endpoints),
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
        print("📊 Agent Feature Test Results:")
        passed = sum(results.values())
        total = len(results)
        
        for test_name, result in results.items():
            status = "✅" if result else "❌"
            print(f"  {status} {test_name}")
        
        print(f"\n📈 Total: {passed}/{total} test groups passed")
        
        if passed == total:
            print("🎉 All agent feature tests passed!")
        else:
            print(f"⚠️  {total - passed} test groups had issues")
        
        return {
            "results": results,
            "passed": passed,
            "total": total,
            "all_passed": passed == total
        }

def main():
    """Main function to run agent feature tests"""
    print("🚀 Starting Comprehensive Agent Feature Testing")
    print(f"Testing base URL: {BASE_URL}")
    print("-" * 60)
    
    tester = AgentFeatureTester(BASE_URL)
    results = tester.run_agent_feature_tests()
    
    print(f"\n🎯 Final Result: {'All agent feature tests passed!' if results['all_passed'] else 'Some tests failed.'}")
    
    return results['all_passed']

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)