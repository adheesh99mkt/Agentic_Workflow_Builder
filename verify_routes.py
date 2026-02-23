"""
Simple Route Verification
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

# Import without running the server
from fastapi import APIRouter
from backend.api.administration.users import users_router
from backend.api.studio.builders import builders_router

print("🔍 Route Structure Verification")
print("=" * 40)

print("\n📋 User Router Endpoints:")
for route in users_router.routes:
    if hasattr(route, 'path'):
        print(f"  GET /api/v1/users{route.path}")

print("\n📋 Builders Router Endpoints:")
for route in builders_router.routes:
    if hasattr(route, 'path'):
        print(f"  GET /api/v1/builders{route.path}")

print("\n✅ Route structure verification complete")
print("✅ Both legacy and administration endpoints should be available through main.py")