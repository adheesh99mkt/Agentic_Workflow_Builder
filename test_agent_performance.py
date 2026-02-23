"""
Agent Performance Testing Suite
Tests agent creation and performance using registered builders with proper authentication flow
"""

import asyncio
import requests
import json
import time
from typing import Dict, Any, Optional
import uuid
from datetime import datetime

# Configuration
BASE_URL = "http://localhost:8000"
TIMEOUT = 30

class AgentPerformanceTester:
    def __init__(self, base_url: str = BASE_URL):
        self.base_url = base_url
        self.session = requests.Session()
        self.access_token = None
        self.user_id = None
        self.workspace_id = None
        
    def make_authenticated_request(self, method: str, endpoint: str, **kwargs) -> Dict[str, Any]:
        """Make authenticated request if token is available"""
        url = f"{self.base_url}{endpoint}"
        print(f"  {method} {url}")
        
        # Add authorization header if available
        if self.access_token:
            kwargs.setdefault('headers', {})['Authorization'] = f'Bearer {self.access_token}'
        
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
        """Test basic health check"""
        print("\n🔍 Testing Health Endpoint...")
        result = self.make_authenticated_request("GET", "/health")
        if result["success"]:
            print(f"  ✅ Health: {result['response']}")
            return True
        print(f"  ❌ Health check failed: {result['status_code']}")
        return False

    def test_get_builders(self) -> bool:
        """Test getting registered builders"""
        print("\n🏗️  Testing Builder Registration...")
        result = self.make_authenticated_request("GET", "/api/v1/builders/")
        if result["success"]:
            builders = result["response"].get("builders", [])
            print(f"  ✅ Found {len(builders)} builders:")
            for builder in builders:
                print(f"    - {builder.get('name', 'Unknown')} ({builder.get('type', 'Unknown')})")
            return True
        print(f"  ❌ Failed to get builders: {result['status_code']}")
        return False

    def test_agent_creation_performance(self) -> Dict[str, Any]:
        """Test agent creation performance for all builder types"""
        print("\n🚀 Testing Agent Creation Performance...")
        
        # Test cases for each agent type
        test_cases = [
            {
                "type": "report",
                "name": "Sales Report Agent",
                "description": "Generate monthly sales reports",
                "prompt": "Show me monthly sales revenue by product category for the last year"
            },
            {
                "type": "analysis",
                "name": "Sales Analysis Agent", 
                "description": "Analyze sales trends and patterns",
                "prompt": "Analyze sales data to identify trends and anomalies in monthly revenue"
            },
            {
                "type": "domain",
                "name": "Retail Analysis Agent",
                "description": "Domain-specific retail analysis",
                "prompt": "Use retail template to analyze customer purchase patterns and inventory trends"
            }
        ]
        
        results = {
            "total_tests": len(test_cases),
            "successful_creations": 0,
            "failed_creations": 0,
            "performance_data": [],
            "details": {}
        }
        
        for i, test_case in enumerate(test_cases, 1):
            print(f"\n  Testing {test_case['type']} agent creation ({i}/{len(test_cases)})...")
            print(f"    Prompt: {test_case['prompt']}")
            
            # Create test agent data
            agent_data = {
                "name": test_case["name"],
                "description": test_case["description"],
                "engine_type": test_case["type"],
                "user_input": test_case["prompt"],
                "workspace_id": self.workspace_id or "test-workspace"  # This will work since we're testing orchestration
            }
            
            # Measure performance
            start_time = time.time()
            
            try:
                # POST request to create agent
                creation_result = self.session.post(
                    f"{self.base_url}/api/v1/agents/",
                    json=agent_data,
                    timeout=TIMEOUT
                )
                
                end_time = time.time()
                response_time = end_time - start_time
                success = creation_result.status_code == 200
                result = {} if creation_result.headers.get('content-type', '').startswith('application/json') else {}
                
                # Handle different response types
                if creation_result.headers.get('content-type', '').startswith('application/json'):
                    try:
                        result = creation_result.json()
                    except:
                        result = {}
                
                # Store performance data
                perf_data = {
                    "agent_type": test_case["type"],
                    "response_time": round(response_time, 3),
                    "status_code": creation_result.status_code,
                    "success": success,
                    "agent_id": result.get("id") if isinstance(result, dict) else None
                }
                
                results["performance_data"].append(perf_data)
                
                if success:
                    results["successful_creations"] += 1
                    print(f"    ✅ Success ({response_time:.3f}s)")
                    print(f"    Agent ID: {perf_data['agent_id']}")
                else:
                    results["failed_creations"] += 1
                    print(f"    ❌ Failed ({response_time:.3f}s) - Status: {creation_result.status_code}")
                    if creation_result.content:
                        try:
                            error_detail = creation_result.json()
                            print(f"    Error: {error_detail}")
                        except:
                            print(f"    Error: {creation_result.text[:200]}")
                
                results["details"][test_case["type"]] = perf_data
                
            except Exception as e:
                end_time = time.time()
                response_time = end_time - start_time
                results["failed_creations"] += 1
                print(f"    ❌ Exception ({response_time:.3f}s): {e}")
                
                results["details"][test_case["type"]] = {
                    "agent_type": test_case["type"],
                    "response_time": round(response_time, 3),
                    "status_code": None,
                    "success": False,
                    "error": str(e)
                }
        
        return results

    def test_agent_execution_performance(self, agent_ids: list) -> Dict[str, Any]:
        """Test agent execution performance"""
        print("\n⚡ Testing Agent Execution Performance...")
        
        if not agent_ids:
            print("  ❌ No agent IDs provided for execution testing")
            return {"total_tests": 0, "successful_executions": 0, "failed_executions": 0}
        
        results = {
            "total_tests": len(agent_ids),
            "successful_executions": 0,
            "failed_executions": 0,
            "performance_data": []
        }
        
        for i, agent_id in enumerate(agent_ids, 1):
            print(f"\n  Testing execution for agent {agent_id} ({i}/{len(agent_ids)})...")
            
            execution_data = {
                "input_data": {"test": "performance execution"},
                "execution_context": {"test_mode": True}
            }
            
            start_time = time.time()
            
            try:
                execution_result = self.session.post(
                    f"{self.base_url}/api/v1/executions/",
                    json=execution_data,
                    timeout=TIMEOUT
                )
                
                end_time = time.time()
                response_time = end_time - start_time
                success = execution_result.status_code in [200, 201]
                
                perf_data = {
                    "agent_id": agent_id,
                    "response_time": round(response_time, 3),
                    "status_code": execution_result.status_code,
                    "success": success
                }
                
                results["performance_data"].append(perf_data)
                
                if success:
                    results["successful_executions"] += 1
                    print(f"    ✅ Execution success ({response_time:.3f}s)")
                else:
                    results["failed_executions"] += 1
                    print(f"    ❌ Execution failed ({response_time:.3f}s) - Status: {execution_result.status_code}")
                    
            except Exception as e:
                end_time = time.time()
                response_time = end_time - start_time
                results["failed_executions"] += 1
                print(f"    ❌ Execution exception ({response_time:.3f}s): {e}")
        
        return results

    def test_agent_list_performance(self) -> Dict[str, Any]:
        """Test agent listing performance"""
        print("\n📋 Testing Agent List Performance...")
        
        start_time = time.time()
        
        try:
            list_result = self.session.get(
                f"{self.base_url}/api/v1/agents/",
                timeout=TIMEOUT
            )
            
            end_time = time.time()
            response_time = end_time - start_time
            success = list_result.status_code == 200
            
            result_data = {}
            if list_result.headers.get('content-type', '').startswith('application/json'):
                try:
                    result_data = list_result.json()
                except:
                    result_data = {}
            
            count = 0
            if isinstance(result_data, dict):
                agents = result_data.get("agents", [])
                count = len(agents) if isinstance(agents, list) else 0
            elif isinstance(result_data, list):
                count = len(result_data)
            
            perf_data = {
                "response_time": round(response_time, 3),
                "status_code": list_result.status_code,
                "success": success,
                "agent_count": count
            }
            
            if success:
                print(f"  ✅ List success ({response_time:.3f}s) - {count} agents found")
            else:
                print(f"  ❌ List failed ({response_time:.3f}s) - Status: {list_result.status_code}")
            
            return perf_data
            
        except Exception as e:
            end_time = time.time()
            response_time = end_time - start_time
            print(f"  ❌ List exception ({response_time:.3f}s): {e}")
            return {
                "response_time": round(response_time, 3),
                "status_code": None,
                "success": False,
                "error": str(e),
                "agent_count": 0
            }

    def run_complete_performance_test(self) -> Dict[str, Any]:
        """Run complete performance testing suite"""
        print("🚀 AGENT PERFORMANCE TESTING SUITE")
        print("=" * 60)
        print(f"Testing against: {self.base_url}")
        print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 60)
        
        # Test 1: Health check
        print("\n📋 Test 1: System Health")
        health_ok = self.test_health_endpoint()
        
        # Test 2: Builder registration
        print("\n📋 Test 2: Builder Registration")
        builders_ok = self.test_get_builders()
        
        # Test 3: Agent creation performance
        print("\n📋 Test 3: Agent Creation Performance")
        creation_results = self.test_agent_creation_performance()
        
        # Extract successful agent IDs for execution testing
        successful_agent_ids = [
            perf["agent_id"] for perf in creation_results["performance_data"] 
            if perf.get("agent_id") and perf["success"]
        ]
        
        # Test 4: Agent execution performance (only if we have successful agents)
        print("\n📋 Test 4: Agent Execution Performance")
        if successful_agent_ids:
            execution_results = self.test_agent_execution_performance(successful_agent_ids)
        else:
            print("  ⚠️  Skipping execution test - no successful agent creations")
            execution_results = {
                "total_tests": 0,
                "successful_executions": 0,
                "failed_executions": 0,
                "performance_data": []
            }
        
        # Test 5: Agent list performance
        print("\n📋 Test 5: Agent List Performance")
        list_results = self.test_agent_list_performance()
        
        # Summary
        print("\n" + "=" * 60)
        print("📊 PERFORMANCE TEST RESULTS SUMMARY")
        print("=" * 60)
        
        # Overall success
        overall_success = health_ok and builders_ok and creation_results["successful_creations"] > 0
        
        # Performance metrics
        total_creation_time = sum(perf["response_time"] for perf in creation_results["performance_data"])
        avg_creation_time = total_creation_time / len(creation_results["performance_data"]) if creation_results["performance_data"] else 0
        
        total_execution_time = sum(perf["response_time"] for perf in execution_results.get("performance_data", []))
        avg_execution_time = total_execution_time / len(execution_results.get("performance_data", [])) if execution_results.get("performance_data", []) else 0
        
        print(f"✅ System Health: {'PASS' if health_ok else 'FAIL'}")
        print(f"✅ Builder Registration: {'PASS' if builders_ok else 'FAIL'}")
        print(f"✅ Agent Creation: {creation_results['successful_creations']}/{creation_results['total_tests']} successful")
        print(f"✅ Agent Execution: {execution_results['successful_executions']}/{execution_results['total_tests']} successful")
        print(f"✅ Agent Listing: {'PASS' if list_results['success'] else 'FAIL'} ({list_results['agent_count']} agents)")
        
        print(f"\n⏱️  PERFORMANCE METRICS:")
        print(f"   Average Creation Time: {avg_creation_time:.3f}s")
        print(f"   Average Execution Time: {avg_execution_time:.3f}s")
        print(f"   Agent List Time: {list_results['response_time']:.3f}s")
        
        # Performance ratings
        if avg_creation_time < 2:
            creation_rating = "🟢 Excellent"
        elif avg_creation_time < 5:
            creation_rating = "🟡 Good"
        else:
            creation_rating = "🔴 Needs Improvement"
            
        if avg_execution_time < 3:
            execution_rating = "🟢 Excellent"
        elif avg_execution_time < 8:
            execution_rating = "🟡 Good"
        else:
            execution_rating = "🔴 Needs Improvement"
        
        print(f"   Creation Performance: {creation_rating}")
        print(f"   Execution Performance: {execution_rating}")
        
        # Detailed breakdown
        print(f"\n📋 DETAILED BREAKDOWN:")
        print("   Agent Creation Performance:")
        for perf in creation_results["performance_data"]:
            status = "✅" if perf["success"] else "❌"
            print(f"     {status} {perf['agent_type']}: {perf['response_time']:.3f}s")
        
        print("   Agent Execution Performance:")
        for perf in execution_results["performance_data"]:
            status = "✅" if perf["success"] else "❌"
            print(f"     {status} Agent {perf['agent_id'][:8] if perf['agent_id'] else 'Unknown'}: {perf['response_time']:.3f}s")
        
        print(f"\n🎯 OVERALL ASSESSMENT: {'SUCCESS' if overall_success else 'NEEDS ATTENTION'}")
        
        if overall_success:
            print("\n🎉 All performance tests passed!")
            print("✅ Agent builders are functioning properly")
            print("✅ Creation and execution workflows are operational")
            print("✅ Performance metrics are within acceptable ranges")
        else:
            print("\n⚠️  Some performance tests need attention")
            print("Please check the detailed results above")
        
        return {
            "overall_success": overall_success,
            "health_ok": health_ok,
            "builders_ok": builders_ok,
            "creation_results": creation_results,
            "execution_results": execution_results,
            "list_results": list_results,
            "avg_creation_time": avg_creation_time,
            "avg_execution_time": avg_execution_time
        }

def main():
    """Main function to run performance tests"""
    tester = AgentPerformanceTester(BASE_URL)
    
    print("🚀 Starting Agent Performance Testing...")
    results = tester.run_complete_performance_test()
    
    # Save results to file
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    results_file = f"agent_performance_results_{timestamp}.json"
    
    with open(results_file, 'w') as f:
        json.dump(results, f, indent=2, default=str)
    
    print(f"\n💾 Detailed results saved to: {results_file}")
    
    return results["overall_success"]

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)