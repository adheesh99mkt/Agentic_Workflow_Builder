#!/usr/bin/env python3
"""
Test script to verify the workspace middleware fix
"""
import asyncio
from fastapi import Request
from starlette.datastructures import Headers
from backend.middleware.workspaces import workspaceIsolationMiddleware
from backend.middleware.auth import verify_token, TokenData


async def test_workspace_middleware_fix():
    print("🧪 Testing Workspace Middleware Fix")
    print("=" * 50)
    
    # Create a mock request with authorization header
    headers = Headers({
        "authorization": "Bearer fake-token-for-testing",
        "x-workspace-id": "fake-workspace-id",
        "content-type": "application/json"
    })
    
    request = Request({
        "type": "http",
        "method": "GET",
        "path": "/api/v1/agents/test-id",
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

        # This will likely fail due to the fake token, but we want to see 
        # if it gets past the duplicate processing issue
        result = await middleware(request, mock_call_next)
        print(f"✅ Middleware test passed: {result}")
        
    except Exception as e:
        print(f"❌ Middleware test failed: {e}")
        import traceback
        traceback.print_exc()
        
        # Check if it's related to the original issue
        if "duplicate" in str(e).lower() or "workspace_context_set" in str(e):
            print("⚠️  Issue might be related to duplicate processing prevention")
        else:
            print("⚠️  Different error than expected")


if __name__ == "__main__":
    asyncio.run(test_workspace_middleware_fix())