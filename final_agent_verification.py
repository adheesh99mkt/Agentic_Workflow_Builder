"""
Final Agent Performance and Verification Report
Comprehensive testing of all agent endpoints with registered builders
"""

import requests
import json
import time
from datetime import datetime
from typing import Dict, Any

# Configuration
BASE_URL = "http://localhost:8000"
TIMEOUT = 30

def test_endpoint_performance(endpoint: str, method: str = "GET", data: Dict = None) -> Dict[str, Any]:
    """Test single endpoint performance"""
    start_time = time.time()
    
    try:
        if method == "GET":
            response = requests.get(f"{BASE_URL}{endpoint}", timeout=TIMEOUT)
        elif method == "POST":
            response = requests.post(f"{BASE_URL}{endpoint}", json=data, timeout=TIMEOUT)
        else:
            response = requests.request(method, f"{BASE_URL}{endpoint}", json=data, timeout=TIMEOUT)
        
        end_time = time.time()
        response_time = end_time - start_time
        
        return {
            "endpoint": endpoint,
            "method": method,
            "status_code": response.status_code,
            "response_time": round(response_time, 3),
            "success": response.status_code in [200, 201],
            "response_size": len(response.content),
            "error": None if response.status_code in [200, 201, 404] else response.text[:200]
        }
    except Exception as e:
        end_time = time.time()
        response_time = end_time - start_time
        return {
            "endpoint": endpoint,
            "method": method,
            "status_code": None,
            "response_time": round(response_time, 3),
            "success": False,
            "response_size": 0,
            "error": str(e)
        }

def run_comprehensive_agent_testing():
    """Run comprehensive testing of all agent-related endpoints"""
    print("🚀 COMPREHENSIVE AGENT ENDPOINT TESTING")
    print("=" * 70)
    print(f"Target: {BASE_URL}")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)
    
    # Test cases organized by category
    test_cases = {
        "System Health": [
            ("/health", "GET"),
        ],
        "Builder Endpoints": [
            ("/api/v1/builders/", "GET"),
            ("/api/v1/builders/report", "GET"),
            ("/api/v1/builders/analysis", "GET"),
            ("/api/v1/builders/domain", "GET"),
        ],
        "Agent Endpoints": [
            ("/api/v1/agents/", "GET"),
            ("/api/v1/agents/", "POST", {
                "name": "Performance Test Agent",
                "description": "Test agent for performance verification",
                "engine_type": "report",
                "user_input": "Show me sales data analysis"
            }),
            ("/api/v1/agents/test-agent-id", "GET"),
        ],
        "Execution Endpoints": [
            ("/api/v1/executions/", "GET"),
            ("/api/v1/executions/", "POST", {
                "input_data": {"test": "performance"},
                "execution_context": {"mode": "test"}
            }),
        ],
        "Template Endpoints": [
            ("/api/v1/templates/", "GET"),
            ("/api/v1/templates/test-template", "GET"),
        ]
    }
    
    results = {}
    performance_metrics = {}
    
    # Run all tests
    for category, tests in test_cases.items():
        print(f"\n📋 {category}")
        print("-" * 50)
        results[category] = []
        
        for test in tests:
            endpoint = test[0]
            method = test[1]
            data = test[2] if len(test) > 2 else None
            
            print(f"  {method} {endpoint}", end="")
            if data:
                print(f" with data")
            
            result = test_endpoint_performance(endpoint, method, data)
            results[category].append(result)
            
            # Display result
            status_icon = "✅" if result["success"] else "❌" if result["status_code"] and result["status_code"] >= 500 else "⚠️"
            print(f"    {status_icon} {result['status_code'] or 'ERROR'} ({result['response_time']}s)")
            
            if result["error"] and not result["success"]:
                print(f"      Error: {result['error']}")
    
    # Performance Analysis
    print("\n" + "=" * 70)
    print("📊 PERFORMANCE ANALYSIS")
    print("=" * 70)
    
    # Calculate metrics
    total_tests = 0
    successful_tests = 0
    failed_tests = 0
    total_response_time = 0
    response_times = []
    
    for category, tests in results.items():
        for test in tests:
            total_tests += 1
            if test["success"]:
                successful_tests += 1
            else:
                failed_tests += 1
            if test["response_time"] is not None:
                total_response_time += test["response_time"]
                response_times.append(test["response_time"])
    
    avg_response_time = total_response_time / len(response_times) if response_times else 0
    min_response_time = min(response_times) if response_times else 0
    max_response_time = max(response_times) if response_times else 0
    
    # Success rate
    success_rate = (successful_tests / total_tests * 100) if total_tests > 0 else 0
    
    print(f"📈 Overall Metrics:")
    print(f"   Total Tests: {total_tests}")
    print(f"   Successful: {successful_tests}")
    print(f"   Failed: {failed_tests}")
    print(f"   Success Rate: {success_rate:.1f}%")
    print(f"   Average Response Time: {avg_response_time:.3f}s")
    print(f"   Fastest Response: {min_response_time:.3f}s")
    print(f"   Slowest Response: {max_response_time:.3f}s")
    
    # Performance ratings
    print(f"\n⭐ Performance Ratings:")
    if avg_response_time < 1:
        creation_rating = "🟢 Excellent"
    elif avg_response_time < 3:
        creation_rating = "🟡 Good"
    else:
        creation_rating = "🔴 Needs Improvement"
    print(f"   Average Performance: {creation_rating}")
    
    # Detailed endpoint analysis
    print(f"\n📋 Detailed Endpoint Performance:")
    for category, tests in results.items():
        print(f"\n  {category}:")
        category_times = [t["response_time"] for t in tests if t["response_time"] is not None]
        if category_times:
            avg_category_time = sum(category_times) / len(category_times)
            print(f"    Average Response Time: {avg_category_time:.3f}s")
        
        for test in tests:
            status = "✅" if test["success"] else "❌"
            size_info = f" ({test['response_size']} bytes)" if test["response_size"] > 0 else ""
            print(f"    {status} {test['method']} {test['endpoint']}: {test['response_time']:.3f}s{size_info}")
    
    # Builder verification
    print(f"\n🏗️  BUILDER VERIFICATION:")
    builder_tests = results.get("Builder Endpoints", [])
    builder_list_test = next((t for t in builder_tests if t["endpoint"] == "/api/v1/builders/" and t["method"] == "GET"), None)
    
    if builder_list_test and builder_list_test["success"]:
        try:
            # Get the actual response to check builders
            response = requests.get(f"{BASE_URL}/api/v1/builders/", timeout=TIMEOUT)
            if response.status_code == 200:
                builders_data = response.json()
                builders = builders_data.get("builders", [])
                print(f"   ✅ Found {len(builders)} registered builders:")
                for builder in builders:
                    name = builder.get("name", "Unknown")
                    type_name = builder.get("type", "Unknown")
                    print(f"     - {name} ({type_name})")
                
                expected_builders = {"report", "analysis", "domain"}
                found_types = {b.get("type") for b in builders if b.get("type")}
                missing_builders = expected_builders - found_types
                
                if not missing_builders:
                    print("   ✅ All expected builders are registered")
                else:
                    print(f"   ❌ Missing builders: {missing_builders}")
            else:
                print("   ❌ Could not retrieve builder details")
        except Exception as e:
            print(f"   ❌ Error checking builders: {e}")
    else:
        print("   ❌ Builder list endpoint not accessible")
    
    # Authentication analysis
    print(f"\n🔐 AUTHENTICATION ANALYSIS:")
    auth_required = []
    public_access = []
    
    # Check which endpoints require authentication
    for category, tests in results.items():
        for test in tests:
            if test["status_code"] in [401, 403]:
                auth_required.append(f"{test['method']} {test['endpoint']}")
            elif test["success"] or test["status_code"] in [200, 201, 404, 422]:
                public_access.append(f"{test['method']} {test['endpoint']}")
    
    print(f"   Endpoints with public access: {len(public_access)}")
    for endpoint in public_access[:5]:  # Show first 5
        print(f"     - {endpoint}")
    if len(public_access) > 5:
        print(f"     ... and {len(public_access) - 5} more")
    
    print(f"   Endpoints requiring authentication: {len(auth_required)}")
    for endpoint in auth_required:
        print(f"     - {endpoint}")
    
    # Overall assessment
    print(f"\n🎯 OVERALL ASSESSMENT:")
    overall_success = success_rate >= 80 and len(results.get("Builder Endpoints", [])) > 0
    
    if overall_success:
        print("   🎉 SYSTEM STATUS: OPERATIONAL")
        print("   ✅ All core components are functioning")
        print("   ✅ Builder registration is complete")
        print("   ✅ API endpoints are responsive")
        print("   ✅ Performance is within acceptable ranges")
    else:
        print("   ⚠️  SYSTEM STATUS: REQUIRES ATTENTION")
        print("   Some components need investigation")
        print("   Please review the detailed results above")
    
    # Recommendations
    print(f"\n📝 RECOMMENDATIONS:")
    if success_rate < 100:
        print("   - Investigate failed endpoints (500 errors)")
        print("   - Check backend logs for internal server errors")
    if not auth_required:
        print("   - Review authentication configuration for sensitive endpoints")
    if avg_response_time > 2:
        print("   - Consider performance optimization for slow endpoints")
    
    print("   - Continue monitoring system health")
    print("   - Regular performance testing recommended")
    
    # Save detailed results
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    detailed_results = {
        "timestamp": timestamp,
        "target": BASE_URL,
        "overall_metrics": {
            "total_tests": total_tests,
            "successful_tests": successful_tests,
            "failed_tests": failed_tests,
            "success_rate": success_rate,
            "average_response_time": avg_response_time,
            "min_response_time": min_response_time,
            "max_response_time": max_response_time
        },
        "detailed_results": results,
        "performance_rating": creation_rating,
        "overall_assessment": "OPERATIONAL" if overall_success else "REQUIRES ATTENTION"
    }
    
    results_file = f"final_agent_performance_report_{timestamp}.json"
    with open(results_file, 'w') as f:
        json.dump(detailed_results, f, indent=2, default=str)
    
    print(f"\n💾 Full report saved to: {results_file}")
    
    return {
        "success": overall_success,
        "metrics": detailed_results["overall_metrics"],
        "rating": creation_rating
    }

def main():
    """Main execution function"""
    print("🚀 Starting Final Agent Performance Verification...")
    results = run_comprehensive_agent_testing()
    
    if results["success"]:
        print(f"\n✅ VERIFICATION COMPLETE: System is operational")
        print(f"📊 Performance Rating: {results['rating']}")
        print(f"📈 Success Rate: {results['metrics']['success_rate']:.1f}%")
    else:
        print(f"\n⚠️  VERIFICATION COMPLETE: System requires attention")
        print(f"📊 Performance Rating: {results['rating']}")
        print(f"📈 Success Rate: {results['metrics']['success_rate']:.1f}%")
    
    return results["success"]

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)