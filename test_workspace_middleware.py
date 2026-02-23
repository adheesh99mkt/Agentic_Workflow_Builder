#!/usr/bin/env python3
"""
Test workspace middleware functionality
"""
import asyncio
from fastapi import Request
from starlette.datastructures import Headers
from backend.middleware.workspaces import workspaceIsolationMiddleware
from backend.middleware.auth import verify_token, TokenData

async def test_workspace_middleware():
    print("🧪 Testing Workspace Middleware")
    print("=" * 40)
    
    # Create a mock request with authorization header
    headers = Headers({
        "authorization": "Bearer fake-token-for-testing",
        "content-type": "application/json"
    })
    
    request = Request({
        "type": "http",
        "method": "POST",
        "path": "/api/v1/executions/",
        "headers": headers.raw,
        "query_string": b"",
        "scheme": "http",
        "server": ("localhost", 8000),
        "client": ("127.0.0.1", 12345)
    })
    
    # Create middleware instance
    middleware = workspaceIsolationMiddleware()
    
    # Test the middleware call method
    try:
        print("Testing middleware __call__ method...")
        
        # Create a mock call_next function
        async def mock_call_next(req):
            print("✅ call_next called successfully")
            return {"status": "success", "message": "Request processed"}
        
        # This will likely fail due to the fake token, but we want to see if it gets past the enum issue
        result = await middleware(request, mock_call_next)
        print(f"✅ Middleware test passed: {result}")
        
    except Exception as e:
        print(f"❌ Middleware test failed: {e}")
        import traceback
        traceback.print_exc()
        
        # Check if it's the enum error we've seen before
        if "RUNNING" in str(e):
            print("⚠️  This is the enum error we've seen before")
        else:
            print("❓ This is a different error")

if __name__ == "__main__":
    asyncio.run(test_workspace_middleware())